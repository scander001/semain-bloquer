#!/usr/bin/env python3
"""Local web server and Google OR-Tools CP-SAT scheduler for the college exam app."""
from __future__ import annotations

import io
import json
import re
import hmac
import os
import threading
import unicodedata
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
STATE_FILE = Path(os.environ.get('EXAM_STATE_FILE', ROOT / 'data' / 'current_state.json')).resolve()
STATE_LOCK = threading.Lock()
try:
    from ortools.sat.python import cp_model
    ORTOOLS_ERROR = None
except Exception as exc:  # Explain the installation command to the UI if missing.
    cp_model = None
    ORTOOLS_ERROR = str(exc)

try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    DOCX_ERROR = None
except Exception as exc:
    Document = None
    DOCX_ERROR = str(exc)


def normalized(value):
    text = unicodedata.normalize('NFKD', str(value or '').casefold())
    text = ''.join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r'[^a-z0-9]', '', text)


def clock_minutes(value):
    try:
        hh, mm = (int(p) for p in value.split(':', 1))
        return hh * 60 + mm
    except Exception:
        return None


def exam_duration(exam):
    start, end = clock_minutes(exam.get('start')), clock_minutes(exam.get('end'))
    if start is None or end is None:
        return 0
    duration = end - start
    return duration if duration >= 0 else duration + 24 * 60


def exam_classes(exam, classes):
    slot = normalized(str(exam.get('slot', '')).replace(' ', ''))
    level_map = {'7eme': {'7eme'}, '8eme': {'8eme'}, '9eme': {'9eme'}, '8eme9eme': {'8eme', '9eme'}}
    levels = level_map.get(slot, {slot})
    return [c for c in classes if normalized(c.get('level')) in levels]


def exam_groups(exam, classes):
    groups = []
    rooms = exam.get('rooms') or {}
    for cls in exam_classes(exam, classes):
        for group in ('G1', 'G2'):
            groups.append({
                'examId': str(exam.get('id', '')),
                'subject': str(exam.get('subject', '')),
                'classId': str(cls.get('id', '')),
                'className': str(cls.get('name', 'Classe sans nom')),
                'level': str(cls.get('level', '')),
                'group': group,
                'room': str(rooms.get(f"{cls.get('id', '')}:{group}", '')).strip(),
            })
    return groups


def get_teacher_subjects(teacher):
    values = teacher.get('subjects', teacher.get('subject', []))
    if isinstance(values, str):
        return [x.strip() for x in values.split(',') if x.strip()]
    return [str(x).strip() for x in (values or []) if str(x).strip()]


def get_teacher_classes(teacher):
    values = teacher.get('classes', teacher.get('classNames', []))
    if isinstance(values, str):
        return [x.strip() for x in values.split(',') if x.strip()]
    return [str(x).strip() for x in (values or []) if str(x).strip()]


def conflict_types(teacher, exam, group):
    conflicts = []
    subject = normalized(group.get('subject') or exam.get('subject'))
    if subject and subject in {normalized(s) for s in get_teacher_subjects(teacher)}:
        conflicts.append('matière enseignée')
    taught = {normalized(x) for x in get_teacher_classes(teacher)}
    if normalized(group.get('className')) in taught or normalized(group.get('classId')) in taught:
        conflicts.append('classe enseignée')
    return conflicts


def build_schedule_tasks(exams, classes):
    tasks = []
    for exam in exams:
        start = clock_minutes(exam.get('start'))
        end = clock_minutes(exam.get('end'))
        duration = end - start if start is not None and end is not None else 0
        day = datetime.fromisoformat(str(exam.get('date'))).date().toordinal()
        for group in exam_groups(exam, classes):
            tasks.append({
                'taskId': f"{exam.get('id')}:{group['classId']}:{group['group']}",
                'examId': str(exam.get('id', '')), 'exam': exam, 'group': group,
                'date': str(exam.get('date')), 'startMinute': start, 'endMinute': end,
                'startAbs': day * 1440 + start, 'endAbs': day * 1440 + end,
                'durationMinutes': duration,
            })
    return tasks


def build_time_segments(exams, tasks):
    by_date = {}
    for ti, task in enumerate(tasks):
        by_date.setdefault(task['date'], []).append((ti, task))
    segments = []
    for date, day_tasks in sorted(by_date.items()):
        boundaries = sorted({p for _, t in day_tasks for p in (t['startMinute'], t['endMinute'])})
        for start, end in zip(boundaries, boundaries[1:]):
            active = [ti for ti, task in day_tasks if task['startMinute'] < end and task['endMinute'] > start]
            if active:
                segments.append({'date': date, 'startMinute': start, 'endMinute': end,
                                 'durationMinutes': end - start, 'activeTaskIndexes': active})
    return segments


def format_clock(minute):
    minute %= 1440
    return f'{minute // 60:02d}:{minute % 60:02d}'


def validate_payload(payload):
    teachers = payload.get('teachers') or []
    classes = payload.get('classes') or []
    exams = payload.get('exams') or []
    if not teachers:
        raise ValueError("Ajoutez d’abord la liste des professeurs.")
    if not exams:
        raise ValueError("Ajoutez d’abord les examens du calendrier.")
    if not classes:
        raise ValueError("Ajoutez les classes et leurs niveaux.")
    if len({str(t.get('id')) for t in teachers}) != len(teachers):
        raise ValueError("Chaque professeur doit avoir un identifiant unique. Réimportez les données depuis l’application.")
    for idx, exam in enumerate(exams, 1):
        if not exam.get('date') or not exam.get('start') or not exam.get('end'):
            raise ValueError(f"La fiche examen {idx} doit avoir une date, une heure de début et une heure de fin.")
        start, end = clock_minutes(exam.get('start')), clock_minutes(exam.get('end'))
        if start is None or end is None or end <= start:
            raise ValueError(f"La fiche examen {idx} doit avoir une heure de fin postérieure à son heure de début.")
        try:
            datetime.fromisoformat(str(exam.get('date')))
        except Exception:
            raise ValueError(f"La date de la fiche examen {idx} n’est pas valide.")
        if not exam_classes(exam, classes):
            raise ValueError(f"Aucune classe ne correspond au niveau « {exam.get('slot')} ».")
    tasks = build_schedule_tasks(exams, classes)
    segments = build_time_segments(exams, tasks)
    # A given class group cannot sit two exams at once.
    for i, left in enumerate(tasks):
        for right in tasks[i + 1:]:
            if (left['date'] == right['date'] and left['group']['classId'] == right['group']['classId']
                and left['group']['group'] == right['group']['group']
                and max(left['startMinute'], right['startMinute']) < min(left['endMinute'], right['endMinute'])):
                raise ValueError(f"Le groupe {left['group']['className']} {left['group']['group']} a deux examens qui se chevauchent.")
    for segment in segments:
        active_count = len(segment['activeTaskIndexes'])
        if active_count > len(teachers):
            raise ValueError(f"Le {segment['date']} de {format_clock(segment['startMinute'])} à {format_clock(segment['endMinute'])}, {active_count} groupes sont en examen en même temps mais seulement {len(teachers)} professeurs sont saisis.")
    return teachers, classes, exams, tasks, segments


def solve_assignments(payload):
    if cp_model is None:
        raise RuntimeError('OR-Tools CP-SAT est absent. Installez les dépendances avec : pip install -r requirements.txt')
    teachers, classes, exams, tasks, segments = validate_payload(payload)
    rooms_by_name = {str(r.get('name')): r.get('maxStudents', r.get('capacity')) for r in (payload.get('rooms') or [])}
    for task in tasks:
        task['group']['roomMaxStudents'] = rooms_by_name.get(task['group'].get('room'))
    model = cp_model.CpModel()
    teacher_count = len(teachers)
    task_count = len(tasks)
    total_duty_minutes = sum(segment['durationMinutes'] for segment in segments)
    assign = {}
    conflict_cost_terms = []
    intervals_by_teacher = [[] for _ in teachers]

    for task_i, task in enumerate(tasks):
        exam, group = task['exam'], task['group']
        task_vars = []
        for ti, teacher in enumerate(teachers):
            var = model.NewBoolVar(f'x_task{task_i}_t{ti}')
            assign[(task_i, ti)] = var
            task_vars.append(var)
            kinds = conflict_types(teacher, exam, group)
            if kinds:
                conflict_cost_terms.append(len(kinds) * var)
            interval = model.NewOptionalIntervalVar(
                task['startAbs'], task['durationMinutes'], task['endAbs'], var,
                f'int_task{task_i}_t{ti}')
            intervals_by_teacher[ti].append(interval)
        model.Add(sum(task_vars) == 1)

    # A professor may supervise several exams on the same day only if their
    # time intervals do not overlap. All other available teachers are reserves.
    for teacher_intervals in intervals_by_teacher:
        if teacher_intervals:
            model.AddNoOverlap(teacher_intervals)

    conflict_total = sum(conflict_cost_terms) if conflict_cost_terms else 0
    surveillance_expr = [sum(task['durationMinutes'] * assign[(task_i, ti)]
                             for task_i, task in enumerate(tasks))
                         for ti in range(teacher_count)]
    replacement_expr = [total_duty_minutes - surveillance_expr[ti] for ti in range(teacher_count)]
    max_sup = model.NewIntVar(0, total_duty_minutes, 'max_surveillance_minutes')
    min_sup = model.NewIntVar(0, total_duty_minutes, 'min_surveillance_minutes')
    max_rep = model.NewIntVar(0, total_duty_minutes, 'max_replacement_minutes')
    min_rep = model.NewIntVar(0, total_duty_minutes, 'min_replacement_minutes')
    for ti in range(teacher_count):
        model.Add(max_sup >= surveillance_expr[ti])
        model.Add(min_sup <= surveillance_expr[ti])
        model.Add(max_rep >= replacement_expr[ti])
        model.Add(min_rep <= replacement_expr[ti])
    spread_sup, spread_rep = max_sup - min_sup, max_rep - min_rep
    combined_spread = spread_sup + spread_rep
    total_surveillance = sum(task['durationMinutes'] for task in tasks)
    total_replacement = total_duty_minutes * teacher_count - total_surveillance
    deviations = []
    for ti in range(teacher_count):
        sup_dev = model.NewIntVar(0, total_duty_minutes * teacher_count, f'sup_dev_{ti}')
        rep_dev = model.NewIntVar(0, total_duty_minutes * teacher_count, f'rep_dev_{ti}')
        model.AddAbsEquality(sup_dev, surveillance_expr[ti] * teacher_count - total_surveillance)
        model.AddAbsEquality(rep_dev, replacement_expr[ti] * teacher_count - total_replacement)
        deviations.extend([sup_dev, rep_dev])
    total_deviation = sum(deviations)
    fairness_objective = total_deviation * (2 * total_duty_minutes + 1) + combined_spread

    def run(time_limit=5):
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = time_limit
        solver.parameters.num_search_workers = 8
        solver.parameters.random_seed = 29
        status = solver.Solve(model)
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return None, solver, status
        return solver, solver, status

    # First balance hours (with spread as a tie-breaker), then minimize
    # subject/class conflicts without sacrificing the best balance found.
    model.Minimize(fairness_objective)
    solver, _, status = run()
    if solver is None:
        raise RuntimeError('Le solveur n’a pas trouvé d’affectation complète. Vérifiez les examens simultanés et l’effectif professeur.')
    fairness_best = int(solver.Value(fairness_objective))
    model.Add(fairness_objective == fairness_best)
    model.Minimize(conflict_total)
    solver2, _, status2 = run()
    if solver2 is not None:
        solver = solver2
        conflict_best = int(solver.Value(conflict_total)) if conflict_cost_terms else 0
    else:
        conflict_best = int(solver.Value(conflict_total)) if conflict_cost_terms else 0

    hours = {str(t.get('id')): {'surveillanceMinutes': 0, 'replacementMinutes': 0,
                                'supervisionCount': 0, 'replacementCount': 0,
                                'conflictCount': 0} for t in teachers}
    task_results = []
    for task_i, task in enumerate(tasks):
        selected = next(ti for ti in range(teacher_count) if solver.Value(assign[(task_i, ti)]) == 1)
        teacher = teachers[selected]
        conflicts = conflict_types(teacher, task['exam'], task['group'])
        teacher_id = str(teacher.get('id'))
        hours[teacher_id]['surveillanceMinutes'] += task['durationMinutes']
        hours[teacher_id]['supervisionCount'] += 1
        hours[teacher_id]['conflictCount'] += len(conflicts)
        task_results.append({**task['group'], 'date': task['date'],
                             'startMinute': task['startMinute'], 'endMinute': task['endMinute'],
                             'durationMinutes': task['durationMinutes'], 'teacherId': teacher_id,
                             'teacherName': str(teacher.get('name', 'Professeur sans nom')),
                             'conflicts': conflicts})

    time_results = []
    for segment in segments:
        active = [task_results[i] for i in segment['activeTaskIndexes']]
        assigned_ids = {g['teacherId'] for g in active}
        substitutes = []
        for teacher in teachers:
            teacher_id = str(teacher.get('id'))
            if teacher_id not in assigned_ids:
                hours[teacher_id]['replacementMinutes'] += segment['durationMinutes']
                hours[teacher_id]['replacementCount'] += 1
                substitutes.append({'teacherId': teacher_id, 'teacherName': str(teacher.get('name', 'Professeur sans nom'))})
        time_results.append({
            'date': segment['date'], 'start': format_clock(segment['startMinute']),
            'end': format_clock(segment['endMinute']), 'durationMinutes': segment['durationMinutes'],
            'groups': [{k: g[k] for k in ('examId','subject','classId','className','level','group','room','roomMaxStudents','teacherId','teacherName','conflicts')} for g in active],
            'substitutes': substitutes, 'supervisorsRequired': len(active),
            'replacementCount': len(substitutes),
            'activeExamIds': sorted({g['examId'] for g in active}),
        })

    exam_results = []
    for exam in exams:
        exam_id = str(exam.get('id', ''))
        assigned_groups = [g for g in task_results if g['examId'] == exam_id]
        matching_periods = [period for period in time_results if any(g['examId'] == exam_id for g in period['groups'])]
        substitutes_by_id = {}
        for period in matching_periods:
            for teacher in period['substitutes']:
                substitutes_by_id[teacher['teacherId']] = teacher
        reserves = [{'start': p['start'], 'end': p['end'], 'durationMinutes': p['durationMinutes'],
                     'replacementCount': p['replacementCount'], 'teachers': p['substitutes'],
                     'sharedPool': len(p['activeExamIds']) > 1}
                    for p in matching_periods]
        max_active = max((p['supervisorsRequired'] for p in matching_periods), default=len(assigned_groups))
        min_active = min((p['supervisorsRequired'] for p in matching_periods), default=len(assigned_groups))
        exam_results.append({
            'examId': exam_id, 'date': str(exam.get('date')), 'slot': str(exam.get('slot')),
            'subject': str(exam.get('subject')), 'start': str(exam.get('start')), 'end': str(exam.get('end')),
            'durationMinutes': exam_duration(exam),
            'groups': [{k: g[k] for k in ('classId','className','level','group','room','roomMaxStudents','teacherId','teacherName','conflicts')} for g in assigned_groups],
            'substitutes': list(substitutes_by_id.values()), 'reservePeriods': reserves,
            'supervisorsRequired': len(assigned_groups), 'eventSupervisorsRequired': max_active,
            'replacementCount': len(reserves[0]['teachers']) if reserves else 0,
            'replacementCountMin': max(0, teacher_count - max_active),
            'replacementCountMax': max(0, teacher_count - min_active),
            'sharedReplacementPool': any(p['sharedPool'] for p in reserves),
            'missingRooms': sum(1 for g in assigned_groups if not g['room']),
            'conflictCount': sum(len(g['conflicts']) for g in assigned_groups),
        })

    teacher_stats = []
    for teacher in teachers:
        tid = str(teacher.get('id'))
        stat = hours[tid]
        work = stat['surveillanceMinutes'] + stat['replacementMinutes']
        teacher_stats.append({
            'teacherId': tid, 'teacherName': str(teacher.get('name', 'Professeur sans nom')),
            **stat, 'workMinutes': work,
            'surveillanceHours': round(stat['surveillanceMinutes'] / 60, 2),
            'replacementHours': round(stat['replacementMinutes'] / 60, 2),
            'workHours': round(work / 60, 2),
        })
    def spread(key):
        values = [x[key] for x in teacher_stats]
        return max(values, default=0) - min(values, default=0)
    warnings = []
    for exam in exam_results:
        if exam['missingRooms']:
            warnings.append(f"{exam['date']} · {exam['slot']} · {exam['subject']} : {exam['missingRooms']} salle(s) non renseignée(s).")
        if exam['conflictCount']:
            warnings.append(f"{exam['date']} · {exam['slot']} · {exam['subject']} : {exam['conflictCount']} conflit(s) matière/classe signalé(s).")
    return {
        'generatedAt': datetime.now().isoformat(timespec='minutes'), 'solver': 'Google OR-Tools CP-SAT',
        'optimizationStatus': 'OPTIMAL' if status == cp_model.OPTIMAL and status2 == cp_model.OPTIMAL else 'FEASIBLE',
        'objective': {'avoidableConflictCount': conflict_best,
                      'surveillanceSpreadMinutes': spread('surveillanceMinutes'),
                      'replacementSpreadMinutes': spread('replacementMinutes'),
                      'workSpreadMinutes': spread('workMinutes')},
        'assumptions': ['Les heures de remplacement comptent pendant tout le temps où le professeur est disponible comme remplaçant pendant une plage d’examen.',
                        'Les créneaux qui se chevauchent partagent une équipe : le même professeur ne peut surveiller deux groupes simultanément.',
                        'Tous les professeurs non affectés à un groupe actif sont considérés remplaçants pendant cette période.',
                        'L’équilibre des heures est optimisé en premier ; les conflits matière/classe sont minimisés ensuite.'],
        'events': time_results, 'exams': exam_results, 'teacherStats': teacher_stats, 'warnings': warnings,
    }


def create_docx(payload):
    if Document is None:
        raise RuntimeError('python-docx est absent. Installez les dépendances avec : pip install -r requirements.txt')
    data = payload.get('data') or {}
    result = payload.get('assignments') or {}
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.55)
    normal = doc.styles['Normal']
    normal.font.name = 'Arial'
    normal.font.size = Pt(9)
    title = doc.add_heading('SURVEILLANCE DES EXAMENS', 0)
    title.alignment = 1
    subtitle = doc.add_paragraph('Liste des surveillants et des remplaçants · à afficher en salle des professeurs')
    subtitle.alignment = 1
    doc.add_paragraph(f"État généré le {result.get('generatedAt', datetime.now().strftime('%d/%m/%Y %H:%M'))}")
    exams = result.get('exams') or []
    for ei, exam in enumerate(exams):
        if ei:
            doc.add_page_break()
        doc.add_heading(f"{exam.get('subject', 'Examen')} — {exam.get('slot', '')}", level=1)
        p = doc.add_paragraph()
        p.add_run('Date : ').bold = True; p.add_run(f"{exam.get('date','')}     ")
        p.add_run('Horaire : ').bold = True; p.add_run(f"{exam.get('start','')} – {exam.get('end','')}     ")
        p.add_run('Durée : ').bold = True; p.add_run(f"{exam.get('durationMinutes',0)//60} h {exam.get('durationMinutes',0)%60:02d} min")
        pool_note = ' ; le pool de réserve varie selon les périodes qui se chevauchent' if exam.get('sharedReplacementPool') else ''
        doc.add_paragraph(f"Groupes surveillés pour ce niveau : {exam.get('supervisorsRequired',0)}    |    Remplaçants{pool_note}")
        table = doc.add_table(rows=1, cols=5)
        table.style = 'Light Shading Accent 1'
        headers = ['Classe / groupe', 'Salle', 'Capacité max.', 'Professeur surveillant', 'Remarque']
        for cell, text in zip(table.rows[0].cells, headers):
            cell.text = text
            for run in cell.paragraphs[0].runs:
                run.bold = True
        for group in exam.get('groups', []):
            row = table.add_row().cells
            row[0].text = f"{group.get('className','')} · {group.get('group','')}"
            row[1].text = group.get('room') or 'À préciser'
            capacity = group.get('roomMaxStudents')
            row[2].text = f'{capacity} élèves' if capacity else 'À renseigner'
            row[3].text = group.get('teacherName','')
            row[4].text = ' / '.join(group.get('conflicts') or [])
        doc.add_heading('Pool de remplaçants par période', level=2)
        reserve_periods = exam.get('reservePeriods') or []
        if reserve_periods:
            reserve_table = doc.add_table(rows=1, cols=3)
            reserve_table.style = 'Light Shading Accent 1'
            for cell, text in zip(reserve_table.rows[0].cells, ['Période', 'Nombre', 'Professeurs disponibles']):
                cell.text = text
                for run in cell.paragraphs[0].runs: run.bold = True
            for period in reserve_periods:
                row = reserve_table.add_row().cells
                row[0].text = f"{period.get('start','')}–{period.get('end','')}"
                row[1].text = str(period.get('replacementCount', 0))
                row[2].text = ', '.join(x.get('teacherName','') for x in period.get('teachers', [])) or 'Aucun'
        else:
            doc.add_paragraph('Aucun remplaçant disponible pour ce créneau.')
        if exam.get('conflictCount'):
            p = doc.add_paragraph()
            run = p.add_run(f"Attention : {exam['conflictCount']} affectation(s) comporte(nt) un conflit matière/classe.")
            run.bold = True; run.font.color.rgb = RGBColor(170, 65, 45)
    doc.add_page_break()
    doc.add_heading('Statistiques individuelles des professeurs', level=1)
    stats = result.get('teacherStats') or []
    table = doc.add_table(rows=1, cols=5)
    table.style = 'Light Shading Accent 1'
    for cell, text in zip(table.rows[0].cells, ['Professeur', 'Surveillance (h)', 'Remplacement (h)', 'Travail total (h)', 'Conflits']):
        cell.text = text
        for run in cell.paragraphs[0].runs: run.bold = True
    for teacher in stats:
        row = table.add_row().cells
        row[0].text = teacher['teacherName']
        row[1].text = f"{teacher['surveillanceHours']:.2f}"
        row[2].text = f"{teacher['replacementHours']:.2f}"
        row[3].text = f"{teacher['workHours']:.2f}"
        row[4].text = str(teacher['conflictCount'])
    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


class Handler(BaseHTTPRequestHandler):
    server_version = 'CollegeExamPlanner/1.0'

    def send_json(self, status, value):
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = unquote(self.path.split('?', 1)[0])
        if path == '/api/state':
            try:
                with STATE_LOCK:
                    state = json.loads(STATE_FILE.read_text(encoding='utf-8')) if STATE_FILE.is_file() else None
                if state is not None and not all(isinstance(state.get(key), list) for key in ('teachers', 'classes', 'exams')):
                    raise ValueError('Le fichier centralisé est invalide.')
                self.send_json(200, {'state': state, 'authConfigured': bool(os.environ.get('EXAM_ADMIN_PASSWORD'))})
            except Exception as exc:
                self.send_json(500, {'error': f'Impossible de lire les données centrales : {exc}'})
            return
        if path == '/api/health':
            self.send_json(200, {'ok': True, 'ortools': cp_model is not None,
                                 'docx': Document is not None,
                                 'message': ORTOOLS_ERROR if cp_model is None else 'Ready'})
            return
        if path == '/': path = '/index.html'
        target = (ROOT / path.lstrip('/')).resolve()
        if target == STATE_FILE or not str(target).startswith(str(ROOT)) or not target.is_file():
            self.send_json(404, {'error': 'Not found'})
            return
        content = target.read_bytes()
        ctype = 'text/html; charset=utf-8' if target.suffix == '.html' else 'application/octet-stream'
        if target.suffix == '.css': ctype = 'text/css; charset=utf-8'
        if target.suffix == '.js': ctype = 'text/javascript; charset=utf-8'
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        path = self.path.split('?', 1)[0]
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length <= 0 or length > 20_000_000:
                self.send_json(400, {'error': 'Requête vide ou trop volumineuse.'})
                return
            payload = json.loads(self.rfile.read(length).decode('utf-8'))
            if path == '/api/auth':
                configured = os.environ.get('EXAM_ADMIN_PASSWORD')
                supplied = str(payload.get('password', ''))
                valid = bool(configured) and hmac.compare_digest(supplied, configured)
                self.send_json(200 if valid else (503 if not configured else 401),
                               {'ok': valid, 'error': None if valid else ('Mot de passe directeur non configuré sur le serveur.' if not configured else 'Mot de passe incorrect.')})
                return
            if path == '/api/state':
                configured = os.environ.get('EXAM_ADMIN_PASSWORD')
                supplied = self.headers.get('X-Admin-Password', '')
                if not configured:
                    self.send_json(503, {'error': 'Connexion désactivée : configurez EXAM_ADMIN_PASSWORD sur le serveur.'})
                    return
                if not hmac.compare_digest(supplied, configured):
                    self.send_json(401, {'error': 'Accès directeur requis.'})
                    return
                if not all(isinstance(payload.get(key), list) for key in ('teachers', 'classes', 'exams')):
                    self.send_json(400, {'error': 'Données incomplètes : professeurs, classes et examens sont requis.'})
                    return
                payload.setdefault('subjects', [])
                payload.setdefault('rooms', [])
                payload['rooms'] = [dict(room, maxStudents=room.get('maxStudents') if room.get('maxStudents') is not None else room.get('capacity')) for room in payload['rooms'] if isinstance(room, dict)]
                payload.pop('exportedAt', None)
                STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
                temporary = STATE_FILE.with_name(STATE_FILE.name + '.tmp')
                with STATE_LOCK:
                    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
                    os.replace(temporary, STATE_FILE)
                self.send_json(200, {'ok': True})
                return
            if path == '/api/assign':
                result = solve_assignments(payload)
                self.send_json(200, result)
                return
            if path == '/api/report':
                content = create_docx(payload)
                self.send_response(200)
                self.send_header('Content-Type', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
                self.send_header('Content-Disposition', 'attachment; filename="rapport-surveillance-examens.docx"')
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return
            self.send_json(404, {'error': 'Route API inconnue.'})
        except ValueError as exc:
            self.send_json(400, {'error': str(exc)})
        except RuntimeError as exc:
            self.send_json(503, {'error': str(exc)})
        except Exception as exc:
            self.send_json(500, {'error': f'Erreur interne : {exc}'})

    def log_message(self, fmt, *args):
        print('[web] %s - %s' % (self.address_string(), fmt % args))


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '4173'))
    host = os.environ.get('HOST', '0.0.0.0')
    print(f'Serving exam planner on http://{host}:{port} (CP-SAT: {cp_model is not None})')
    ThreadingHTTPServer((host, port), Handler).serve_forever()

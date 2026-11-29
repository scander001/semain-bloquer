#!/usr/bin/env python3
"""Démarrage local : demande un mot de passe temporaire et lance le serveur."""
from getpass import getpass
import os
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
if not os.environ.get('EXAM_ADMIN_PASSWORD'):
    print('Configuration locale du directeur (mot de passe utilisé par ce serveur local uniquement).')
    while True:
        first = getpass('Choisissez un mot de passe local (12 caractères minimum) : ')
        if len(first) < 12:
            print('Le mot de passe doit contenir au moins 12 caractères.')
            continue
        second = getpass('Confirmez le mot de passe : ')
        if first != second:
            print('Les mots de passe ne correspondent pas. Réessayez.')
            continue
        os.environ['EXAM_ADMIN_PASSWORD'] = first
        break

os.environ.setdefault('PORT', '4173')
os.environ.setdefault('HOST', '127.0.0.1')
runpy.run_path(str(ROOT / 'app.py'), run_name='__main__')

"""
Management command to set up pgvector extension in PostgreSQL.
Run this after creating the database.
"""
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Set up pgvector extension in PostgreSQL database'

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            try:
                cursor.execute("CREATE EXTENSION IF NOT EXISTS vector;")
                self.stdout.write(
                    self.style.SUCCESS('Successfully set up pgvector extension')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(
                        f'Could not set up pgvector extension: {e}\n'
                        'You can install it manually: CREATE EXTENSION vector;'
                    )
                )


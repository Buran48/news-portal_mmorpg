from django.core.management.base import BaseCommand
from board.models import Category


class Command(BaseCommand):

    def handle(self, *args, **options):
        cats = [
            'танки',
            'хилы',
            'дд',
            'торговцы',
            'гилдмастеры',
            'квестгиверы',
            'кузнецы',
            'кожевники',
            'зельевары',
            'мастера заклинаний'
        ]

        for name in cats:
            Category.objects.get_or_create(name=name)

        print('категории созданы')
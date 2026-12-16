import time
import schedule
from django.core.management.base import BaseCommand
from magazinSnowboardStart.tasks import afiseaza_salut


class Command(BaseCommand):
    help = "Rulează task-urile programate"

    def handle(self, *args, **kwargs):
        self.stdout.write("Scheduler pornit. Mesajul va apărea o dată la 2 secunde...")
        schedule.every(2).seconds.do(afiseaza_salut)

        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            self.stdout.write("\nScheduler oprit.")


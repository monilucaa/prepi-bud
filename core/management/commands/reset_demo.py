from django.core.management.base import BaseCommand, CommandError

from core.models import User


class Command(BaseCommand):
    help = "Development only: delete the user and everything linked to it, to start setup again."

    def add_arguments(self, parser):
        parser.add_argument("--yes", action="store_true", help="Confirm that all local data is deleted.")

    def handle(self, *args, **options):
        if not options["yes"]:
            raise CommandError("This deletes all local data. Run again with --yes to confirm.")
        deleted, _ = User.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f"Deleted {deleted} records. Open the app to start again."))

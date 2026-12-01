from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandError

from catalog.models import Product


class Command(BaseCommand):
    help = "Создание группы модераторов продуктов"

    def handle(self, *args, **options):
        content_type = ContentType.objects.get_for_model(Product)

        permission_codenames = [
            "can_unpublish_product",
            "delete_product",
        ]

        permissions = Permission.objects.filter(
            content_type=content_type,
            codename__in=permission_codenames,
        )

        if permissions.count() != len(permission_codenames):
            raise CommandError(
                "Не найдены необходимые разрешения. "
                "Проверьте модель Product и выполните миграции."
            )

        group, created = Group.objects.get_or_create(
            name="Модератор продуктов"
        )

        group.permissions.set(permissions)

        self.stdout.write(
            self.style.SUCCESS(
                f"Группа '{group.name}' успешно настроена."
            )
        )
import uuid

from django.db import migrations


def queue_orders_without_notifications(apps, schema_editor):
    Order = apps.get_model("orders", "Order")
    OrderNotification = apps.get_model("orders", "OrderNotification")
    database = schema_editor.connection.alias
    queued_order_ids = OrderNotification.objects.using(database).values_list(
        "order_id",
        flat=True,
    )
    missing_order_ids = (
        Order.objects.using(database)
        .exclude(pk__in=queued_order_ids)
        .values_list("pk", flat=True)
    )

    for order_id in missing_order_ids.iterator():
        OrderNotification.objects.using(database).create(
            order_id=order_id,
            idempotency_key=uuid.uuid4(),
            status="pending",
        )


class Migration(migrations.Migration):

    dependencies = [
        ("orders", "0002_ordernotification"),
    ]

    operations = [
        migrations.RunPython(
            queue_orders_without_notifications,
            migrations.RunPython.noop,
        ),
    ]

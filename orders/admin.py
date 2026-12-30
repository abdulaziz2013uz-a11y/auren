from django.contrib import admin
from django.db.models import Q
from django.utils import timezone

from .models import Order, OrderNotification, Project, ProjectScreenshot, Testimonial
from .order_notifications import STALE_SENDING_AFTER, deliver_order_notification


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'email', 'phone', 'service', 'package', 'budget', 'created_at', 'telegram_status')
    search_fields = ('name', 'company', 'email', 'phone', 'service', 'package')
    list_filter = ('service', 'package', 'created_at', 'telegram_notification__status')
    actions = ('retry_telegram_notifications',)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('telegram_notification')

    @admin.display(description='Telegram notification')
    def telegram_status(self, order):
        try:
            return order.telegram_notification.get_status_display()
        except OrderNotification.DoesNotExist:
            return 'Not queued'

    @admin.action(description='Retry pending/failed Telegram notifications')
    def retry_telegram_notifications(self, request, queryset):
        retryable = Q(status__in=[
            OrderNotification.Status.PENDING,
            OrderNotification.Status.FAILED,
        ]) | Q(
            status=OrderNotification.Status.SENDING,
            last_attempt_at__lte=timezone.now() - STALE_SENDING_AFTER,
        )
        notification_ids = list(
            OrderNotification.objects.filter(
                order_id__in=queryset.values('pk'),
            ).filter(retryable).values_list('pk', flat=True)
        )

        attempted = 0
        sent = 0
        for notification_id in notification_ids:
            attempted += 1
            sent += deliver_order_notification(notification_id)

        self.message_user(
            request,
            f"Retried {attempted} Telegram notification(s); {sent} sent.",
        )


class ProjectScreenshotInline(admin.StackedInline):
    model = ProjectScreenshot
    extra = 1
    fields = ('image', 'caption', 'order')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'category',
        'client_name',
        'completed_at',
        'is_featured',
        'is_published',
        'screenshot_count',
    )
    list_editable = ('is_featured', 'is_published')
    list_filter = ('is_published', 'is_featured', 'category', 'completed_at')
    search_fields = ('title', 'client_name', 'short_description', 'technologies')
    prepopulated_fields = {'slug': ('title',)}
    inlines = (ProjectScreenshotInline,)
    date_hierarchy = 'completed_at'
    actions = ('publish_projects', 'unpublish_projects')
    fieldsets = (
        ('Project', {
            'fields': (
                'title',
                'slug',
                'client_name',
                'category',
                'completed_at',
            ),
        }),
        ('Presentation', {
            'fields': ('cover_image', 'short_description'),
            'description': 'The cover image and short description appear on project cards.',
        }),
        ('Case study', {
            'fields': ('overview', 'client_requirements', 'solution'),
            'description': 'Leave a blank line between paragraphs.',
        }),
        ('Links and technology', {
            'fields': ('technologies', 'live_url', 'demo_url', 'github_url'),
            'description': 'Live URL wins when set. Otherwise the internal demo path is used, e.g. /demos/luxora/.',
        }),
        ('Visibility', {
            'fields': ('is_featured', 'is_published'),
        }),
    )

    @admin.display(description='Screenshots')
    def screenshot_count(self, project):
        return project.screenshots.count()

    @admin.action(description='Publish selected projects')
    def publish_projects(self, request, queryset):
        updated = queryset.update(is_published=True)
        self.message_user(request, f"{updated} project(s) published.")

    @admin.action(description='Unpublish selected projects')
    def unpublish_projects(self, request, queryset):
        updated = queryset.update(is_published=False)
        self.message_user(request, f"{updated} project(s) unpublished.")



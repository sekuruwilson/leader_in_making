import os
import json
from django.conf import settings
from django.contrib.admin import AdminSite
from django.utils.translation import gettext_lazy as _


class LeaderAdminSite(AdminSite):
    site_header = "Leader in the Making"
    site_title = "Leader in the Making Control Panel"
    index_title = "Dashboard"
    enable_nav_sidebar = True

    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom = [
            path('analytics/', self.admin_view(self.analytics_view), name='analytics'),
            path('media-library/', self.admin_view(self.media_library_view), name='media_library'),
        ]
        return custom + urls

    def index(self, request, extra_context=None):
        from books.models import Book, Order
        from articles.models import Article
        from newsletter.models import Subscriber
        from core.models import ContactMessage

        extra_context = extra_context or {}
        extra_context.update({
            'book_count':                Book.objects.filter(is_published=True).count(),
            'article_count':             Article.objects.filter(is_published=True).count(),
            'subscriber_count':          Subscriber.objects.count(),
            'verified_subscriber_count': Subscriber.objects.filter(is_verified=True).count(),
            'unread_message_count':      ContactMessage.objects.filter(is_read=False).count(),
            'recent_messages':           ContactMessage.objects.order_by('-created_at')[:5],
            'pending_order_count':       Order.objects.filter(status='pending').count(),
            'total_order_count':         Order.objects.count(),
        })
        return super().index(request, extra_context)

    def analytics_view(self, request):
        from datetime import timedelta
        from django.db.models import Count
        from django.db.models.functions import TruncDate
        from django.template.response import TemplateResponse
        from django.utils import timezone
        from core.models import PageView
        from books.models import Order

        today = timezone.localdate()
        seven_days_ago   = today - timedelta(days=7)
        fourteen_days_ago = today - timedelta(days=14)
        thirty_days_ago   = today - timedelta(days=30)

        # KPI stats
        total_views   = PageView.objects.count()
        views_today   = PageView.objects.filter(created_at__date=today).count()
        views_7d      = PageView.objects.filter(created_at__date__gte=seven_days_ago).count()
        unique_pages  = PageView.objects.values('path').distinct().count()
        total_orders  = Order.objects.count()
        orders_7d     = Order.objects.filter(created_at__date__gte=seven_days_ago).count()

        # Top pages
        top_pages = (
            PageView.objects.values('path')
            .annotate(count=Count('id'))
            .order_by('-count')[:10]
        )

        # Section breakdown (group paths by first segment)
        def section_label(path):
            parts = [p for p in path.strip('/').split('/') if p]
            if not parts:
                return 'Home'
            seg = parts[0] if parts[0] not in ('en', 'fr') else (parts[1] if len(parts) > 1 else 'Home')
            mapping = {
                'books': 'Books', 'articles': 'Articles', 'about': 'About',
                'contact': 'Contact', 'services': 'Services', 'newsletter': 'Newsletter',
            }
            return mapping.get(seg, seg.title() or 'Home')

        all_paths = PageView.objects.values('path').annotate(count=Count('id'))
        section_map = {}
        for row in all_paths:
            label = section_label(row['path'])
            section_map[label] = section_map.get(label, 0) + row['count']
        section_labels = list(section_map.keys())
        section_data   = list(section_map.values())

        # Daily views — 30 days
        daily_qs = (
            PageView.objects
            .filter(created_at__date__gte=thirty_days_ago)
            .annotate(day=TruncDate('created_at'))
            .values('day')
            .annotate(count=Count('id'))
            .order_by('day')
        )
        day_map = {row['day']: row['count'] for row in daily_qs}

        # Daily orders — 30 days
        order_qs = (
            Order.objects
            .filter(created_at__date__gte=thirty_days_ago)
            .annotate(day=TruncDate('created_at'))
            .values('day')
            .annotate(count=Count('id'))
            .order_by('day')
        )
        order_map = {row['day']: row['count'] for row in order_qs}

        chart_labels    = []
        chart_data      = []
        chart_data_14   = []
        order_chart     = []

        for i in range(30):
            day = thirty_days_ago + timedelta(days=i)
            chart_labels.append(day.strftime('%b %d'))
            chart_data.append(day_map.get(day, 0))
            order_chart.append(order_map.get(day, 0))

        # 14-day slice for the default view
        chart_labels_14 = chart_labels[16:]
        chart_data_14   = chart_data[16:]
        order_chart_14  = order_chart[16:]

        context = {
            **self.each_context(request),
            'title': _('Analytics'),
            'total_views':   total_views,
            'views_today':   views_today,
            'views_7d':      views_7d,
            'unique_pages':  unique_pages,
            'total_orders':  total_orders,
            'orders_7d':     orders_7d,
            'top_pages':     top_pages,
            'chart_labels':    json.dumps(chart_labels_14),
            'chart_data':      json.dumps(chart_data_14),
            'order_chart':     json.dumps(order_chart_14),
            'chart_labels_30': json.dumps(chart_labels),
            'chart_data_30':   json.dumps(chart_data),
            'order_chart_30':  json.dumps(order_chart),
            'section_labels':  json.dumps(section_labels),
            'section_data':    json.dumps(section_data),
        }
        return TemplateResponse(request, 'admin/analytics.html', context)

    def media_library_view(self, request):
        from django.template.response import TemplateResponse

        media_root = settings.MEDIA_ROOT
        media_url = settings.MEDIA_URL
        IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg'}

        groups = []
        total_files = 0

        if os.path.isdir(media_root):
            for folder_name in sorted(os.listdir(media_root)):
                folder_path = os.path.join(media_root, folder_name)
                if not os.path.isdir(folder_path):
                    continue
                files = []
                for root, dirs, filenames in os.walk(folder_path):
                    dirs.sort()
                    for filename in sorted(filenames):
                        if filename.startswith('.'):
                            continue
                        full_path = os.path.join(root, filename)
                        rel_path = os.path.relpath(full_path, media_root).replace('\\', '/')
                        ext = os.path.splitext(filename)[1].lower()
                        size_bytes = os.path.getsize(full_path)
                        if size_bytes >= 1024 * 1024:
                            size_str = f"{size_bytes / 1024 / 1024:.1f} MB"
                        elif size_bytes >= 1024:
                            size_str = f"{size_bytes / 1024:.1f} KB"
                        else:
                            size_str = f"{size_bytes} B"
                        files.append({
                            'name': filename,
                            'relative_path': rel_path,
                            'ext': ext.lstrip('.').upper(),
                            'is_image': ext in IMAGE_EXTS,
                            'size': size_str,
                        })
                if files:
                    total_files += len(files)
                    groups.append({'folder': folder_name, 'files': files})

        context = {
            **self.each_context(request),
            'title': _('Media Library'),
            'media_groups': groups,
            'total_files': total_files,
            'MEDIA_URL': media_url,
        }
        return TemplateResponse(request, 'admin/media_library.html', context)


leader_admin_site = LeaderAdminSite(name='admin')

from django.contrib import admin
from .models import Issue, Verification


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    list_display = ('issue_type', 'location', 'status', 'created_at')
    list_filter = ('status', 'issue_type', 'created_at')
    search_fields = ('location', 'description')
    list_editable = ('status',)


@admin.register(Verification)
class VerificationAdmin(admin.ModelAdmin):
    list_display = ('issue', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('issue__location', 'comment')
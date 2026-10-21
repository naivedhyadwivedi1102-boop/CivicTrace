from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .models import Issue, Verification


def home(request):
    # Search and Filter query parameters
    query = request.GET.get('q', '').strip()
    issue_filter = request.GET.get('type', '').strip()

    issues_list = Issue.objects.all().order_by('-created_at')

    if query:
        issues_list = issues_list.filter(
            Q(location__icontains=query) | Q(description__icontains=query)
        )

    if issue_filter:
        issues_list = issues_list.filter(issue_type=issue_filter)

    # Live Dashboard Analytics metrics
    total_issues = Issue.objects.count()
    in_progress_count = Issue.objects.filter(status='In Progress').count()
    resolved_count = Issue.objects.filter(status='Resolved').count()
    
    # Recurring count calculation
    recurring_count = sum(1 for item in Issue.objects.all() if item.is_recurring())

    context = {
        'issues': issues_list,
        'total_issues': total_issues,
        'in_progress_count': in_progress_count,
        'resolved_count': resolved_count,
        'recurring_count': recurring_count,
        'search_query': query,
        'selected_type': issue_filter,
    }
    return render(request, 'civic/home.html', context)


def report_issue(request):
    success = False

    if request.method == "POST":
        issue_type = request.POST.get("issue_type", "").strip()
        location = request.POST.get("location", "").strip()
        description = request.POST.get("description", "").strip()
        image = request.FILES.get("image")
        lat = request.POST.get("latitude", "").strip()
        lng = request.POST.get("longitude", "").strip()

        latitude = float(lat) if lat else None
        longitude = float(lng) if lng else None

        if issue_type and location and description:
            Issue.objects.create(
                issue_type=issue_type,
                location=location,
                description=description,
                image=image,
                latitude=latitude,
                longitude=longitude,
            )
            success = True

    return render(request, 'civic/report.html', {'success': success})


def issue_detail(request, pk):
    issue = get_object_or_404(Issue, pk=pk)

    if request.method == "POST":
        verdict = request.POST.get("status", "").strip()
        comment = request.POST.get("comment", "").strip()

        if verdict in ['Fixed', 'Still Broken']:
            Verification.objects.create(
                issue=issue,
                status=verdict,
                comment=comment,
            )
            return redirect('issue_detail', pk=pk)

    verifications = issue.verifications.all().order_by('-created_at')
    return render(request, 'civic/issue_detail.html', {
        'issue': issue,
        'verifications': verifications,
    })
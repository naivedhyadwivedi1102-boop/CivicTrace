from django.db import models


class Issue(models.Model):
    ISSUE_TYPES = [
        ('Pothole', 'Pothole / Damaged Road'),
        ('Streetlight', 'Broken Streetlight'),
        ('Drainage', 'Blocked Drain'),
        ('Garbage', 'Garbage / Waste'),
        ('Other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('Submitted', 'Submitted'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved'),
    ]

    issue_type = models.CharField(max_length=50, choices=ISSUE_TYPES)
    location = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Submitted')
    image = models.ImageField(upload_to='issues/', null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_recurring(self):
        count = Issue.objects.filter(
            location__iexact=self.location.strip(),
            issue_type=self.issue_type
        ).count()
        return count > 1

    def recurring_count(self):
        return Issue.objects.filter(
            location__iexact=self.location.strip(),
            issue_type=self.issue_type
        ).count()

    def __str__(self):
        return f"{self.issue_type} - {self.location} ({self.status})"


class Verification(models.Model):
    VERIFICATION_CHOICES = [
        ('Fixed', 'Verified Fixed'),
        ('Still Broken', 'Still Broken / Poor Repair'),
    ]

    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='verifications')
    status = models.CharField(max_length=20, choices=VERIFICATION_CHOICES)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.issue.issue_type} ({self.issue.id}) - {self.status}"
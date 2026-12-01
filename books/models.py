
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator,
    FileExtensionValidator,
)


# Validate uploaded image size (maximum 2 MB)
def validate_image_size(image):
    max_size = 2 * 1024 * 1024

    if image.size > max_size:
        raise ValidationError("Image size cannot exceed 2 MB.")


# Book Model

class Book(models.Model):

    AVAILABILITY_CHOICES = [
        ('Available', 'Available'),
        ('Reserved', 'Reserved'),
        ('Borrowed', 'Borrowed'),
    ]

    title = models.CharField(max_length=200)

    author = models.CharField(max_length=150)

    isbn = models.CharField(
        max_length=17,
        verbose_name='ISBN'
    )

    edition = models.PositiveSmallIntegerField(
        default=1,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(100)
        ]
    )

    # Total number of copies owned
    copy_count = models.PositiveIntegerField(
        default=1,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(1000)
        ]
    )

    # Number of copies currently available
    available_copies = models.PositiveIntegerField(
        default=1,
        validators=[
            MaxValueValidator(1000)
        ]
    )

    availability_status = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default='Available'
    )

    description = models.TextField(blank=True)

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='books'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


# Borrowing Inquiry Model
class BorrowingInquiry(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='inquiries'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='borrowing_inquiries'
    )

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.book.title}"


# Profile Model
class Profile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    image = models.ImageField(
    upload_to='profile_images/',
    blank=True,
    null=True
)

    def __str__(self):
        return self.user.username

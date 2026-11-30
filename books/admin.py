
from django.contrib import admin
from .models import Book, Profile, BorrowingInquiry


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'author',
        'isbn',
        'edition',
        'copy_count',
        'availability_status',
        'owner',
        'created_at',
    )

    search_fields = ('title', 'author', 'isbn')

    list_filter = ('availability_status', 'created_at')


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    list_display = ('user',)


@admin.register(BorrowingInquiry)
class BorrowingInquiryAdmin(admin.ModelAdmin):

    list_display = (
        'book',
        'user',
        'status',
        'created_at',
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'book__title',
        'user__username',
    )

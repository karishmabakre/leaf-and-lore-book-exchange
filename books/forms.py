
from django import forms
from .models import Book, Profile, BorrowingInquiry


class BookForm(forms.ModelForm):

    class Meta:
        model = Book

        fields = [
            'title',
            'author',
            'isbn',
            'edition',
            'copy_count',
            'availability_status',
            'description',
        ]

        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Write about the book'
            }),
        }


class ProfileForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = ['image']


class BorrowingInquiryForm(forms.ModelForm):

    class Meta:
        model = BorrowingInquiry
        fields = ['message']

        widgets = {
            'message': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Write your borrowing request...'
            }),
        }

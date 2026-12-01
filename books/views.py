
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.db import transaction
from django.views.decorators.http import require_POST

from .models import Book, Profile, BorrowingInquiry
from .forms import BookForm, ProfileForm, BorrowingInquiryForm


# 1. BOOK CATALOG WITH SEARCH AND PAGINATION

def catalog(request):

    books = Book.objects.select_related(
        'owner'
    ).all().order_by('-created_at')

    query = request.GET.get('q', '').strip()

    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(isbn__icontains=query) |
            Q(description__icontains=query)
        )

    status = request.GET.get('status', '').strip()

    if status:
        books = books.filter(availability_status=status)

    paginator = Paginator(books, 6)

    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'books': page_obj,
        'page_obj': page_obj,
        'query': query,
        'status': status,
        'selected_status': status,
    }

    return render(request, 'books/catalog.html', context)


# 2. ADD A NEW BOOK

@login_required
def book_create(request):

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)

        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()

            messages.success(
                request,
                'Your book has been added successfully!'
            )

            return redirect('book_detail', pk=book.pk)

    else:
        form = BookForm()

    return render(request, 'books/book_form.html', {
        'form': form,
        'heading': 'Add a New Book',
    })


# 3. VIEW BOOK DETAILS

def book_detail(request, pk):

    book = get_object_or_404(
        Book.objects.select_related('owner'),
        pk=pk
    )

    form = BorrowingInquiryForm()

    return render(request, 'books/detail.html', {
        'book': book,
        'form': form,
    })


# 4. UPDATE BOOK DETAILS

@login_required
def book_update(request, pk):

    book = get_object_or_404(
        Book,
        pk=pk,
        owner=request.user
    )

    if request.method == 'POST':
        form = BookForm(
            request.POST,
            request.FILES,
            instance=book
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Book details updated successfully!'
            )

            return redirect('book_detail', pk=book.pk)

    else:
        form = BookForm(instance=book)

    return render(request, 'books/book_form.html', {
        'form': form,
        'heading': 'Update Book Details',
        'book': book,
    })


# 5. DELETE A BOOK

# 5. DELETE A BOOK

@login_required
def book_delete(request, pk):

    book = get_object_or_404(
        Book,
        pk=pk,
        owner=request.user
    )

    # GET request: Display confirmation page
    if request.method == 'GET':
        return render(
            request,
            'books/book_confirm_delete.html',
            {'book': book}
        )

    # POST request: Delete the book
    if request.method == 'POST':

        # Check for pending borrowing inquiries
        pending_inquiries = BorrowingInquiry.objects.filter(
            book=book,
            status='Pending'
        ).exists()

        if pending_inquiries:
            messages.error(
                request,
                'You cannot delete a book with pending inquiries.'
            )
            return redirect('book_detail', pk=book.pk)

        book.delete()

        messages.success(
            request,
            'Book deleted successfully!'
        )

        return redirect('catalog')

    return redirect('book_detail', pk=book.pk)

# 6. SUBMIT A BORROWING INQUIRY

@login_required
def borrow_inquiry(request, pk):

    book = get_object_or_404(Book, pk=pk)

    if request.method != 'POST':
        return redirect('book_detail', pk=book.pk)

    if book.owner == request.user:
        messages.error(
            request,
            'You cannot send an inquiry for your own book.'
        )
        return redirect('book_detail', pk=book.pk)

    if book.availability_status != 'Available':
        messages.error(
            request,
            'This book is currently not available.'
        )
        return redirect('book_detail', pk=book.pk)

    existing_inquiry = BorrowingInquiry.objects.filter(
    book=book,
    status='Pending'
).exists()

    if existing_inquiry:
        messages.warning(
            request,
            'You already have a pending inquiry for this book.'
        )
        return redirect('book_detail', pk=book.pk)

    form = BorrowingInquiryForm(request.POST)

    if form.is_valid():

        inquiry = form.save(commit=False)
        inquiry.book = book
        inquiry.user = request.user
        inquiry.save()

        messages.success(
            request,
            'Your borrowing inquiry has been submitted successfully!'
        )

        return redirect('book_detail', pk=book.pk)

    return render(request, 'books/detail.html', {
        'book': book,
        'form': form,
    })


# 7. USER SIGNUP

def signup(request):

    if request.user.is_authenticated:
        return redirect('catalog')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()

            Profile.objects.get_or_create(user=user)

            login(request, user)

            messages.success(
                request,
                'Your account has been created successfully!'
            )

            return redirect('catalog')

    else:
        form = UserCreationForm()

    return render(request, 'registration/signup.html', {
        'form': form,
    })


# 8. USER PROFILE
@login_required
def profile(request):
    profile_obj, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile_obj
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile_obj)

    return render(request, 'books/profile.html', {
        'profile_obj': profile_obj,
        'form': form
    })

# 9. VIEW MY BORROWING INQUIRIES

@login_required
def my_inquiries(request):

    inquiries = BorrowingInquiry.objects.filter(
        user=request.user
    ).select_related(
        'book',
        'book__owner'
    ).order_by('-created_at')

    return render(request, 'books/my_inquiries.html', {
        'inquiries': inquiries,
    })


# 10. VIEW RECEIVED INQUIRIES

@login_required
def received_inquiries(request):

    inquiries = BorrowingInquiry.objects.filter(
        book__owner=request.user
    ).select_related(
        'book',
        'user'
    ).order_by('-created_at')

    return render(request, 'books/received_inquiries.html', {
        'inquiries': inquiries,
    })


# 11. UPDATE BORROWING INQUIRY STATUS

@login_required
@require_POST
def update_inquiry_status(request, pk):

    new_status = request.POST.get('status')

    if new_status not in ['Approved', 'Rejected']:
        messages.error(request, 'Invalid inquiry status.')
        return redirect('received_inquiries')

    with transaction.atomic():

        inquiry = get_object_or_404(
            BorrowingInquiry.objects.select_for_update(),
            pk=pk,
            book__owner=request.user
        )

        if inquiry.status != 'Pending':
            messages.warning(
                request,
                'This inquiry has already been processed.'
            )
            return redirect('received_inquiries')

        if new_status == 'Approved':

            book = Book.objects.select_for_update().get(
                pk=inquiry.book_id
            )

            if book.availability_status != 'Available':
                messages.error(
                    request,
                    'This book is no longer available.'
                )
                return redirect('received_inquiries')

            book.availability_status = 'Borrowed'
            book.save(update_fields=['availability_status'])

        inquiry.status = new_status
        inquiry.save(update_fields=['status'])

    messages.success(
        request,
        f'Borrowing inquiry {new_status.lower()} successfully!'
    )

    return redirect('received_inquiries')

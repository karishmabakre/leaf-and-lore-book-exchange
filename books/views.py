
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.http import require_POST

from .models import Book, Profile, BorrowingInquiry
from .forms import BookForm, ProfileForm, BorrowingInquiryForm


# --------------------------------------------------
# 1. BOOK CATALOG WITH SEARCH AND PAGINATION
# --------------------------------------------------

def catalog(request):

    books = Book.objects.select_related('owner').all().order_by('-created_at')

    # Search books by title, author, ISBN or description
    query = request.GET.get('q', '').strip()

    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(isbn__icontains=query) |
            Q(description__icontains=query)
        )

    # Filter books by availability
    status = request.GET.get('status', '').strip()

    if status:
        books = books.filter(availability_status=status)

    # Display 6 books per page
    paginator = Paginator(books, 6)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {
        'books': page_obj,
        'page_obj': page_obj,
        'query': query,
        'status': status,
    }

    return render(request, 'books/catalog.html', context)


# --------------------------------------------------
# 2. ADD A NEW BOOK
# --------------------------------------------------

@login_required
def book_create(request):

    if request.method == 'POST':

        form = BookForm(request.POST, request.FILES)

        if form.is_valid():

            book = form.save(commit=False)

            # Assign the logged-in user as book owner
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


# --------------------------------------------------
# 3. VIEW BOOK DETAILS
# --------------------------------------------------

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


# --------------------------------------------------
# 4. UPDATE BOOK DETAILS
# --------------------------------------------------

@login_required
def book_update(request, pk):

    # Only the owner can update their book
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


# --------------------------------------------------
# 5. DELETE A BOOK
# --------------------------------------------------

@login_required
@require_POST
def book_delete(request, pk):

    # Only the owner can delete their book
    book = get_object_or_404(
        Book,
        pk=pk,
        owner=request.user
    )

    book.delete()

    messages.success(
        request,
        'Book deleted successfully!'
    )

    return redirect('catalog')


# --------------------------------------------------
# 6. SUBMIT A BORROWING INQUIRY
# --------------------------------------------------

@login_required
def borrow_inquiry(request, pk):

    book = get_object_or_404(Book, pk=pk)

    # Prevent users from requesting their own books
    if book.owner == request.user:

        messages.error(
            request,
            'You cannot send an inquiry for your own book.'
        )

        return redirect('book_detail', pk=book.pk)

    # Prevent requests for unavailable books
    if book.availability_status != 'Available':

        messages.error(
            request,
            'This book is currently not available.'
        )

        return redirect('book_detail', pk=book.pk)

    if request.method == 'POST':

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

    else:
        form = BorrowingInquiryForm()

    return render(request, 'books/detail.html', {
        'book': book,
        'form': form,
    })


# --------------------------------------------------
# 7. USER SIGNUP
# --------------------------------------------------

def signup(request):

    if request.user.is_authenticated:
        return redirect('catalog')

    if request.method == 'POST':

        form = UserCreationForm(request.POST)

        if form.is_valid():

            user = form.save()

            # Create a profile for the new user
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


# --------------------------------------------------
# 8. USER PROFILE
# --------------------------------------------------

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

            messages.success(
                request,
                'Your profile has been updated successfully!'
            )

            return redirect('profile')

    else:
        form = ProfileForm(instance=profile_obj)

    return render(request, 'books/profile.html', {
        'form': form,
        'profile_obj': profile_obj,
        'user': request.user,
    })


# --------------------------------------------------
# 9. VIEW MY BORROWING INQUIRIES
# --------------------------------------------------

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


# --------------------------------------------------
# 10. VIEW INQUIRIES RECEIVED FOR MY BOOKS
# --------------------------------------------------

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


# --------------------------------------------------
# 11. UPDATE BORROWING INQUIRY STATUS
# --------------------------------------------------

@login_required
@require_POST
def update_inquiry_status(request, pk):

    inquiry = get_object_or_404(
        BorrowingInquiry,
        pk=pk,
        book__owner=request.user
    )

    new_status = request.POST.get('status')

    if new_status in ['Approved', 'Rejected']:

        inquiry.status = new_status
        inquiry.save(update_fields=['status'])

        messages.success(
            request,
            f'Borrowing inquiry {new_status.lower()} successfully!'
        )

    else:

        messages.error(
            request,
            'Invalid inquiry status.'
        )

    return redirect('received_inquiries')

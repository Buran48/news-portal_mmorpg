from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.core.mail import send_mail
import random

from .models import Advertisement, Category, OneTimeCode, Response

from .forms import AdvertisementForm, ResponseForm, NewsletterForm

from .tasks import send_newsletter

from django.core.paginator import Paginator


def home(request):
    ads_list = Advertisement.objects.all().order_by('-created_at')
    paginator = Paginator(ads_list, 5)

    page = request.GET.get('page')
    ads = paginator.get_page(page)

    cats = Category.objects.all()
    return render(request, 'board/home.html', {'ads': ads, 'cats': cats})


def send_code(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        email = request.POST.get('email', '')

        if not username or not password:
            return render(request, 'board/send_code.html', {'error': 'заполните все поля'})

        user = User.objects.filter(username=username).first()

        if user:
            if user.is_active and user.check_password(password):
                login(request, user)
                return redirect('home')
            elif user.check_password(password):
                pass
            else:
                return render(request, 'board/send_code.html', {'error': 'неверный пароль'})
        else:
            if not email:
                return render(request, 'board/send_code.html', {'error': 'нужен email для регистрации'})

            user = User.objects.create_user(username=username, password=password, email=email)
            user.is_active = False
            user.save()

        code = str(random.randint(100000, 999999))
        OneTimeCode.objects.create(user=user, code=code)

        send_mail(
            'код подтверждения',
            f'ваш код: {code}',
            'newsporta1700@gmail.com',
            [user.email],
        )

        return render(request, 'board/enter_code.html', {'user': user})

    return render(request, 'board/send_code.html')


def enter_code(request):
    if request.method == 'POST':
        user_id = request.POST['user_id']
        code = request.POST['code']

        user = User.objects.get(id=user_id)

        try:
            otc = OneTimeCode.objects.get(user=user, code=code)
            user.is_active = True
            user.save()
            otc.delete()

            login(request, user)
            return redirect('home')
        except OneTimeCode.DoesNotExist:
            error = 'неверный код'
            return render(request, 'board/enter_code.html', {'error': error, 'user': user})

    user_id = request.GET.get('user_id')
    if user_id:
        user = User.objects.get(id=user_id)
        return render(request, 'board/enter_code.html', {'user': user})

    return redirect('send_code')


def create_ad(request):
    if not request.user.is_authenticated:
        return redirect('send_code')

    if request.method == 'POST':
        form = AdvertisementForm(request.POST)
        if form.is_valid():
            ad = form.save(commit=False)
            ad.author = request.user
            ad.save()
            return redirect('home')
    else:
        form = AdvertisementForm()

    return render(request, 'board/create_ad.html', {'form': form})


def create_response(request, ad_id):
    if not request.user.is_authenticated:
        return redirect('send_code')

    ad = Advertisement.objects.get(id=ad_id)

    if request.method == 'POST':
        form = ResponseForm(request.POST)
        if form.is_valid():
            response = form.save(commit=False)
            response.advertisement = ad
            response.user = request.user
            response.save()

            send_mail(
                'новый комент на ваше объявление',
                f'пользователь {request.user.username} оставил комент на ваше объявление "{ad.title}"',
                'newsporta1700@gmail.com',
                [ad.author.email],
            )

            return redirect('home')
    else:
        form = ResponseForm()

    return render(request, 'board/create_response.html', {'form': form, 'ad': ad})


def my_responses(request):
    if not request.user.is_authenticated:
        return redirect('send_code')

    responses = Response.objects.filter(advertisement__author=request.user)

    my_ads = Advertisement.objects.filter(author=request.user)

    return render(request, 'board/my_responses.html', {
        'responses': responses,
        'my_ads': my_ads,
    })


def accept_response(request, response_id):
    if not request.user.is_authenticated:
        return redirect('send_code')

    response = Response.objects.get(id=response_id)

    if response.advertisement.author == request.user:
        response.is_accepted = True
        response.save()

        send_mail(
            'ваш комент принят',
            f'ваш комент на объявление "{response.advertisement.title}" принят',
            'newsporta1700@gmail.com',
            [response.user.email],
        )

    return redirect('my_responses')


def delete_response(request, response_id):
    if not request.user.is_authenticated:
        return redirect('send_code')

    response = Response.objects.get(id=response_id)

    if response.advertisement.author == request.user:
        response.delete()

    return redirect('my_responses')


def edit_ad(request, ad_id):
    if not request.user.is_authenticated:
        return redirect('send_code')

    ad = Advertisement.objects.get(id=ad_id)

    if ad.author != request.user:
        return redirect('home')

    if request.method == 'POST':
        form = AdvertisementForm(request.POST, instance=ad)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = AdvertisementForm(instance=ad)

    return render(request, 'board/edit_ad.html', {'form': form, 'ad': ad})

def logout_view(request):
    logout(request)
    return redirect('home')


def send_newsletter_view(request):
    if not request.user.is_superuser:
        return redirect('home')

    if request.method == 'POST':
        form = NewsletterForm(request.POST)
        if form.is_valid():
            send_newsletter.delay(
                form.cleaned_data['subject'],
                form.cleaned_data['message']
            )
            return redirect('home')
    else:
        form = NewsletterForm()

    return render(request, 'board/newsletter.html', {'form': form})
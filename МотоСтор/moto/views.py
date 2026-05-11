from django.http import HttpResponse, HttpResponseNotFound, Http404, HttpResponseRedirect, HttpResponsePermanentRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.template.loader import render_to_string
from django.template.defaultfilters import slugify

from moto.forms import PnDForm, UploadFileForm
from moto.models import Moto, Category, TagPost, UploadFiles

menu = [{'title': "О компании", 'url_name': 'about'},
        {'title': "Бренды", 'url_name': 'brands'},
        {'title': "Оплата и доставка", 'url_name': 'pnd'},
        {'title': "Рассрочка", 'url_name': 'installments'},
        {'title': "Контакты", 'url_name': 'contacts'},

        {'title': "CHAT", 'url_name': 'chat'},

]

data_db = [
    {'id': 1, 'title': 'Новогодние скидки', 'content': '''<h1>Новогодние скидки на мотоциклы Zontes</h1>
С 1 декабря по 15 января действует специальное предложение на все модели мотоциклов <strong>Zontes</strong>.Скидка <strong style="color: #CC0000;">-15%</strong> на весь модельный ряд!
Акция распространяется на модели:
<ul>
    <li>Zontes ZT 155 U1 (Sport)</li>
    <li>Zontes ZT 155 T (Scooter)</li>
    <li>Zontes ZT 310 X (Sport touring)</li>
    <li>Zontes ZT 350 T (Maxi-scooter)</li>
</ul>
<strong>Не упустите возможность приобрести мотоцикл по выгодной цене!</strong>
<a href="/contacts/">Узнать подробности у менеджеров</a>''',
'is_published': True},
    {'id': 2, 'title': 'Зимние скидки', 'content': 'Мотоциклы Cyclon -10%', 'is_published': False},
    {'id': 3, 'title': 'Оригинальные запчасти', 'content': 'По новогодним ценам', 'is_published': True},
]

def index(request):
    posts = Moto.published.all()

    data = {
        'title': 'МотоСтор',
        'menu': menu,
        'posts': posts,
        'cat_selected': 0,
    }
    return render(request, 'moto/index.html', context=data)


import os
from django.conf import settings


# def handle_uploaded_file(f):
    # upload_dir = os.path.join(settings.BASE_DIR, 'uploads')

    # print("BASE_DIR:", settings.BASE_DIR)
    # print("UPLOAD_DIR:", upload_dir)
    # print("EXISTS:", os.path.exists(upload_dir))

    # os.makedirs(upload_dir, exist_ok=True)

    # file_path = os.path.join(upload_dir, f.name)
    # print("FILE_PATH:", file_path)

   # with open(file_path, "wb+") as destination:
       # for chunk in f.chunks():
          #  destination.write(chunk)

def about(request):
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            fp = UploadFiles(file=form.cleaned_data['file'])
            fp.save()
    else:
        form = UploadFileForm()
    return render(request, 'moto/about.html', {'title': 'О компании', 'menu': menu, 'form': form})

def show_post(request, post_slug):
    post = get_object_or_404(Moto, slug=post_slug)

    data = {
        'title': post.title,
        'menu': menu,
        'post': post,
        'cat_selected': 1,
    }

    return render(request, 'moto/post.html', data)

def brands(request):
    return render(request, 'moto/brands.html', {'menu': menu, 'title': 'Бренды'})

def pnd(request):
    if request.method == 'POST':
        form = PnDForm(request.POST, request.FILES)
        if form.is_valid():
            # try:
            #    Moto.objects.create(**form.cleaned_data)
            #    return redirect('home')
            # except:
            #    form.add_error(None, 'Ошибка добавления поста')
            form.save()
            return redirect('home')
    else:
        form = PnDForm()
    return render(request, 'moto/pnd.html', {'menu': menu, 'title': 'Оплата и доставка', 'form': form})
def installments(request):
    return render(request, 'moto/installments.html', {'menu': menu, 'title': 'Рассрочка'})

def buyers(request):
    return render(request, 'moto/chat.html', {'menu': menu, 'title': 'Покупателям'})

def contacts(request):
    return render(request, 'moto/contacts.html', {'menu': menu, 'title': 'Контакты'})

def show_category(request, cat_slug):
    category = get_object_or_404(Category, slug=cat_slug)
    posts = Moto.published.filter(cat_id=category.pk)
    data = {
        'title': f'Рубрика: {category.name}',
        'menu': menu,
        'posts': posts,
        'cat_selected': category.pk,
    }
    return render(request, 'moto/index.html', context=data)


def page_not_found(request, exception):
    return HttpResponseNotFound("<h1>Страница не найдена</h1>")

def show_tag_postlist(request, tag_slug):
    tag = get_object_or_404(TagPost, slug=tag_slug)
    posts = tag.tags.filter(is_published=Moto.Status.PUBLISHED)

    data = {
        'title': f'Тег: {tag.tag}',
        'menu': menu,
        'posts': posts,
        'cat_selected': None,
    }

    return render(request, 'moto/index.html', context=data)


from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .gigachat_direct import DirectGigaChat
import json


def chat_view(request):
    return render(request, 'moto/chat.html')


@csrf_exempt
@require_http_methods(["POST"])
def chat_api(request):
    try:
        data = json.loads(request.body)
        message = data.get('message', '')

        if not message:
            return JsonResponse({'error': 'Сообщение не может быть пустым'}, status=400)

        ai_service = DirectGigaChat()
        response = ai_service.get_response(message)

        return JsonResponse({'response': response})

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Неверный формат JSON'}, status=400)
    except Exception as e:
        print(f"Ошибка в views: {e}")
        return JsonResponse({'error': str(e)}, status=500)
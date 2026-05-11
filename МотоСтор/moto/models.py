from django.core.validators import MinLengthValidator, MaxLengthValidator
from django.db import models
from django.template.defaultfilters import slugify
from django.urls import reverse


def translit_to_eng(s: str) -> str:
    d = {'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd',
        'е': 'e', 'ё': 'yo', 'ж': 'zh', 'з': 'z', 'и': 'i', 'к': 'k',
        'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r',
        'с': 's', 'т': 't', 'у': 'u', 'ф': 'f', 'х': 'h', 'ц': 'c', 'ч': 'ch',
        'ш': 'sh', 'щ': 'shch', 'ь': '', 'ы': 'y', 'ъ': '', 'э': 'r', 'ю': 'yu', 'я': 'ya'}

    return "".join(map(lambda x: d[x] if d.get(x, False) else x, s.lower()))


class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_published=Moto.Status.PUBLISHED)

# Create your models here.
class Moto(models.Model):
    class Status(models.IntegerChoices):
        DRAFT = 0, 'Черновик'
        PUBLISHED = 1, 'Опубликовано'

    title = models.CharField(max_length=255, verbose_name = "Заголовок")
    slug = models.SlugField(max_length=255, unique=True, db_index=True, verbose_name= "Slug",
                            validators=[
                            MinLengthValidator(5),
                            MaxLengthValidator(100),])
    photo = models.ImageField(upload_to="photos/%Y/%m/%d/",
                              default=None, blank=True, null=True, verbose_name="Фото")
    content = models.TextField(blank=True, verbose_name= "Текст")
    time_create = models.DateTimeField(auto_now_add=True, verbose_name= "Время создания")
    time_update = models.DateTimeField(auto_now=True, verbose_name= "Время изменения")
    is_published = models.BooleanField(choices=tuple(map(lambda x: (bool(x[0]), x[1]), Status.choices)),
                                       default=Status.PUBLISHED, verbose_name= "Статус")
    cat = models.ForeignKey('Category', on_delete=models.PROTECT, related_name='posts', verbose_name= "Категории")
    tags = models.ManyToManyField('TagPost', blank=True, related_name='tags', verbose_name= "Теги")
    article = models.OneToOneField('Article', on_delete=models.SET_NULL, null=True, blank=True, related_name='moto', verbose_name= "Артикул ")

    objects = models.Manager()
    published = PublishedManager()

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Мотоциклы"
        verbose_name_plural = "Мотоциклы"
        ordering = ['-time_create']
        indexes = [
        models.Index(fields=['-time_create']),
        ]

    def get_absolute_url(self):
        return reverse('post', kwargs={'post_slug': self.slug})

    #def save(self, *args, **kwargs):
    #    self.slug = slugify(translit_to_eng(self.title))
    #    super().save(*args, **kwargs)

class Category(models.Model):
    name = models.CharField(max_length=100, db_index=True, verbose_name= "Категория")
    slug = models.SlugField(max_length=255, unique=True, db_index=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('category', kwargs={'cat_slug': self.slug})

class TagPost(models.Model):
    tag = models.CharField(max_length=100, db_index=True)
    slug = models.SlugField(max_length=255, unique=True, db_index=True)

    def __str__(self):
        return self.tag

    def get_absolute_url(self):
        return reverse('tag', kwargs={'tag_slug': self.slug})

class Article(models.Model):
    number = models.CharField(max_length=100)
    quantity = models.IntegerField(null=True)

    def __str__(self):
        return self.number

class UploadFiles(models.Model):
    file = models.FileField(upload_to='uploads_model')
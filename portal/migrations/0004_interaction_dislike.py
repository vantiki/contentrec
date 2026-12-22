from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('portal', '0003_searchstate')]
    operations = [
        migrations.AlterField(
            model_name='interaction', name='kind',
            field=models.CharField(choices=[
                ('view', 'Просмотр'), ('like', 'Нравится'),
                ('dislike', 'Не интересно'), ('save', 'Избранное'),
            ], max_length=8, verbose_name='Действие'),
        ),
    ]

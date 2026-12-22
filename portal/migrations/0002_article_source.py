from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [('portal','0001_initial')]
    operations = [
        migrations.AddField(model_name='article',name='source',field=models.CharField('Источник',max_length=100,blank=True)),
        migrations.AddField(model_name='article',name='source_url',field=models.URLField('Ссылка на оригинал',max_length=1000,blank=True)),
    ]

from django.db import migrations, models
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies=[('portal','0002_article_source')]
    operations=[migrations.CreateModel(name='SearchState',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('next_page',models.PositiveIntegerField(default=1)),('category',models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,to='portal.category'))])]

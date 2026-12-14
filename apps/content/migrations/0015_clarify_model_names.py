from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('app', '0014_homebanner_publish_menuitem_publish_and_more'),
    ]

    operations = [
        migrations.RenameField(
            model_name='page',
            old_name='type',
            new_name='content_type',
        ),
        migrations.RenameField(
            model_name='page',
            old_name='publish',
            new_name='publish_date',
        ),
        migrations.AlterModelOptions(
            name='message',
            options={'ordering': ['topic', 'position']},
        ),
        migrations.AlterField(
            model_name='message',
            name='page_ptr',
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                parent_link=True,
                primary_key=True,
                related_name='message_page',
                serialize=False,
                to='app.page',
            ),
        ),
        migrations.RemoveConstraint(
            model_name='message',
            name='app_message_unique_parent_position',
        ),
        migrations.RenameField(
            model_name='message',
            old_name='parent',
            new_name='topic',
        ),
        migrations.RenameField(
            model_name='message',
            old_name='audio_all',
            new_name='audio_shared',
        ),
        migrations.AlterField(
            model_name='message',
            name='topic',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='messages',
                to='app.topic',
            ),
        ),
        migrations.AddConstraint(
            model_name='message',
            constraint=models.UniqueConstraint(
                fields=('topic', 'position'),
                name='app_message_unique_topic_position',
            ),
        ),
        migrations.AlterField(
            model_name='topic',
            name='page_ptr',
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                parent_link=True,
                primary_key=True,
                related_name='topic_page',
                serialize=False,
                to='app.page',
            ),
        ),
        migrations.RenameField(
            model_name='topic',
            old_name='is_blog',
            new_name='use_blog_layout',
        ),
        migrations.RenameField(
            model_name='topic',
            old_name='end_msg_tc',
            new_name='closing_message_tc',
        ),
        migrations.RenameField(
            model_name='topic',
            old_name='end_msg_sc',
            new_name='closing_message_sc',
        ),
        migrations.RenameField(
            model_name='banner',
            old_name='font',
            new_name='font_file',
        ),
        migrations.RenameField(
            model_name='banner',
            old_name='subfont',
            new_name='subset_font',
        ),
        migrations.RenameModel(old_name='HomePage', new_name='SiteLanguage'),
        migrations.AlterModelTable(name='sitelanguage', table='site_language'),
        migrations.RenameField(
            model_name='sitelanguage',
            old_name='language',
            new_name='code',
        ),
        migrations.RemoveConstraint(
            model_name='homebanner',
            name='app_homebanner_unique_language_position',
        ),
        migrations.RenameField(
            model_name='homebanner',
            old_name='language',
            new_name='site_language',
        ),
        migrations.RenameField(
            model_name='homebanner',
            old_name='publish',
            new_name='publish_date',
        ),
        migrations.RenameField(
            model_name='homebanner',
            old_name='target_page',
            new_name='page',
        ),
        migrations.AddConstraint(
            model_name='homebanner',
            constraint=models.UniqueConstraint(
                fields=('site_language', 'position'),
                name='app_homebanner_unique_site_language_position',
            ),
        ),
        migrations.RemoveConstraint(
            model_name='promotion',
            name='app_promotion_unique_language_position',
        ),
        migrations.RenameField(
            model_name='promotion',
            old_name='language',
            new_name='site_language',
        ),
        migrations.RenameField(
            model_name='promotion',
            old_name='publish',
            new_name='publish_date',
        ),
        migrations.AddConstraint(
            model_name='promotion',
            constraint=models.UniqueConstraint(
                fields=('site_language', 'position'),
                name='app_promotion_unique_site_language_position',
            ),
        ),
        migrations.RenameField(
            model_name='menuitem',
            old_name='publish',
            new_name='publish_date',
        ),
        migrations.RenameField(
            model_name='contact',
            old_name='ip',
            new_name='ip_address',
        ),
        migrations.AlterModelOptions(
            name='sitelanguage',
            options={'verbose_name': 'Home page', 'verbose_name_plural': 'Home pages'},
        ),
    ]

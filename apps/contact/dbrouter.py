_model_names = {
    'contact': 'contact',
}

def _database_for_model(model_name):
    return _model_names.get(model_name, None)

class ContactDbRouter:
    def db_for_read(self, model, **hints):
        return _database_for_model(model._meta.model_name)

    def db_for_write(self, model, **hints):
        return _database_for_model(model._meta.model_name)

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        target_db = _database_for_model(model_name) or 'default'
        return target_db == db

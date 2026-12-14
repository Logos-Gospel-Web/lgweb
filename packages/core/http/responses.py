from django.http import HttpResponseRedirect


class SeeOtherResponse(HttpResponseRedirect):
    status_code = 303

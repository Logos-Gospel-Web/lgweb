from functools import reduce
import math
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.utils.translation import gettext as _
from django.urls import reverse

from packages.core.lang import Language
from ..selectors.messages import get_messages
from apps.search.services import search_messages
from packages.core.http.context import SiteContext, format_page_title, with_site_context
from packages.core.http.responses import SeeOtherResponse

_PAGE_SIZE = 20

def get_pagination(current: int, page_count: int):
    if page_count <= 1:
        return None
    output = []
    if current > 1:
        # has prev page
        output.append({ 'text': _('上一頁'), 'page': current - 1 })
    if page_count <= 9:
        # show all page options
        for i in range(1, page_count + 1):
            output.append({ 'text': str(i), 'page': i, 'current': i == current })
    elif current <= 5:
        # show 1 2 3 4 5 6 7 .. 20
        for i in range(1, 8):
            output.append({ 'text': str(i), 'page': i, 'current': i == current })
        output.append({ 'text': '…' })
        output.append({ 'text': str(page_count), 'page': page_count })
    else:
        output.append({ 'text': '1', 'page': 1 })
        output.append({ 'text': '…' })
        if current > page_count - 5:
            # show 1 .. 14 15 16 17 18 19 20
            for i in range(page_count - 6, page_count + 1):
                output.append({ 'text': str(i), 'page': i, 'current': i == current })
        else:
            # show 1 .. 8 9 10 11 12 .. 20
            for i in range(current - 2, current + 3):
                output.append({ 'text': str(i), 'page': i, 'current': i == current })
            output.append({ 'text': '…' })
            output.append({ 'text': str(page_count), 'page': page_count })
    if current < page_count:
        # has next page
        output.append({ 'text': _('下一頁'), 'page': current + 1 })
    return output

@with_site_context()
def search(request: HttpRequest, context: SiteContext, lang: Language, keyword: str, page=1) -> HttpResponse:
    if len(keyword) > context.search_max_length:
        return redirect('search', lang=lang, keyword=keyword[:context.search_max_length], page=page)

    result = search_messages(lang, keyword, context.now, page, _PAGE_SIZE)
    message_count = result['totalHits']
    page_title = format_page_title(_('搜尋結果：「%(keyword)s」的%(count)d項結果') % { 'keyword': keyword, 'count': message_count })

    if result['totalHits'] == 0:
        return render(request, 'site/pages/search_empty.html', {
            **context.to_dict(),
            'title': page_title,
            'keyword': keyword,
        })

    if result['totalPages'] < page:
        return redirect('search', lang=lang, keyword=keyword, page=result['totalPages'])

    ids = [hit['id'] for hit in result['hits']]
    message_queryset = get_messages(lang, context.now).filter(id__in=ids)
    message_dict = { msg.id: msg for msg in message_queryset }
    search_results = [{ 'message': message_dict[hit['id']] } | hit['_formatted'] for hit in result['hits'] if hit['id'] in message_dict]

    end_index = page * _PAGE_SIZE
    start_index = end_index - _PAGE_SIZE
    page_count = math.ceil(message_count / _PAGE_SIZE)

    return render(request, 'site/pages/search.html', {
        **context.to_dict(),
        'title': page_title,
        'keyword': keyword,
        'messages': search_results,
        'total': message_count,
        'start_index': start_index + 1,
        'end_index': min(message_count, end_index),
        'pagination': get_pagination(page, page_count),
    })

def search_form(request: HttpRequest, lang) -> HttpResponse:
    keyword = request.GET.get('q', '')
    if keyword:
        return SeeOtherResponse(reverse('search', args=(lang, keyword, 1)))
    else:
        return redirect('home', lang)

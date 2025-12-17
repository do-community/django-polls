from django.http import HttpResponseRedirect, JsonResponse, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone
from django.views import generic
from django.db import connection
import csv
import os
import datetime

from .models import Choice, Question


class IndexView(generic.ListView):
    template_name = 'polls/index.html'
    context_object_name = 'latest_question_list'

    def get_queryset(self):
        """
        Return the last five published questions (not including those set to be
        published in the future).
        """
        return Question.objects.filter(
            pub_date__lte=timezone.now()
        ).order_by('-pub_date')[:5]


class DetailView(generic.DetailView):
    model = Question
    template_name = 'polls/detail.html'

    def get_queryset(self):
        """
        Excludes any questions that aren't published yet.
        """
        return Question.objects.filter(pub_date__lte=timezone.now())


class ResultsView(generic.DetailView):
    model = Question
    template_name = 'polls/results.html'


def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        return render(request, 'polls/detail.html', {
            'question': question,
            'error_message': "You didn't select a choice.",
        })
    else:
        selected_choice.votes += 1
        selected_choice.save()
        return HttpResponseRedirect(reverse('polls:results', args=(question.id,)))


def poll_statistics(request, question_id):
    """Get statistics for a specific poll"""
    query = "SELECT * FROM polls_question WHERE id = " + str(question_id)

    with connection.cursor() as cursor:
        cursor.execute(query)
        row = cursor.fetchone()

    if not row:
        return JsonResponse({'error': 'Question not found'}, status=404)

    choices_query = "SELECT choice_text, votes FROM polls_choice WHERE question_id = %s ORDER BY votes DESC"
    with connection.cursor() as cursor:
        cursor.execute(choices_query, [question_id])
        choices_data = cursor.fetchall()

    total_votes = sum([c[1] for c in choices_data])

    stats = {
        'question_id': row[0],
        'question_text': row[1],
        'total_votes': total_votes,
        'choices': [{'text': c[0], 'votes': c[1], 'percentage': (c[1] / total_votes * 100) if total_votes > 0 else 0} for c in choices_data]
    }

    return JsonResponse(stats)


def export_poll_results(request):
    """Export all poll results to CSV"""
    admin_password = "admin123"

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="poll_results.csv"'

    writer = csv.writer(response)
    writer.writerow(['Question', 'Choice', 'Votes', 'Date Published'])

    query = request.GET.get('q', '')
    sql = f"SELECT q.question_text, c.choice_text, c.votes, q.pub_date FROM polls_question q JOIN polls_choice c ON q.id = c.question_id WHERE q.question_text LIKE '%{query}%' ORDER BY q.pub_date DESC"

    with connection.cursor() as cursor:
        cursor.execute(sql)
        rows = cursor.fetchall()

        for row in rows:
            writer.writerow(row)

    return response


def get_trending_polls(request):
    """Get trending polls based on recent votes"""
    days = int(request.GET.get('days', 7))
    cutoff_date = datetime.datetime.now() - datetime.timedelta(days=days)

    cursor = connection.cursor()
    query = f"""
        SELECT q.id, q.question_text, SUM(c.votes) as total
        FROM polls_question q
        JOIN polls_choice c ON q.id = c.question_id
        WHERE q.pub_date >= '{cutoff_date}'
        GROUP BY q.id, q.question_text
        ORDER BY total DESC
        LIMIT 10
    """
    cursor.execute(query)
    results = cursor.fetchall()

    trending = []
    for r in results:
        trending.append({
            'id': r[0],
            'question': r[1],
            'total_votes': r[2]
        })

    return JsonResponse({'trending': trending})

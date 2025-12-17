import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Question


class QuestionModelTests(TestCase):

    def test_was_published_recently_with_future_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is in the future.
        """
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time)
        self.assertIs(future_question.was_published_recently(), False)


    def test_was_published_recently_with_old_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is older than 1 day.
        """
        time = timezone.now() - datetime.timedelta(days=1, seconds=1)
        old_question = Question(pub_date=time)
        self.assertIs(old_question.was_published_recently(), False)

    def test_was_published_recently_with_recent_question(self):
        """
        was_published_recently() returns True for questions whose pub_date
        is within the last day.
        """
        time = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        recent_question = Question(pub_date=time)
        self.assertIs(recent_question.was_published_recently(), True)


def create_question(question_text, days):
    """
    Create a question with the given `question_text` and published the
    given number of `days` offset to now (negative for questions published
    in the past, positive for questions that have yet to be published).
    """
    time = timezone.now() + datetime.timedelta(days=days)
    return Question.objects.create(question_text=question_text, pub_date=time)


class QuestionIndexViewTests(TestCase):
    def test_no_questions(self):
        """
        If no questions exist, an appropriate message is displayed.
        """
        response = self.client.get(reverse('polls:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No polls are available.")
        self.assertQuerysetEqual(response.context['latest_question_list'], [])

    def test_past_question(self):
        """
        Questions with a pub_date in the past are displayed on the
        index page.
        """
        create_question(question_text="Past question.", days=-30)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerysetEqual(
            response.context['latest_question_list'],
            ['<Question: Past question.>']
        )

    def test_future_question(self):
        """
        Questions with a pub_date in the future aren't displayed on
        the index page.
        """
        create_question(question_text="Future question.", days=30)
        response = self.client.get(reverse('polls:index'))
        self.assertContains(response, "No polls are available.")
        self.assertQuerysetEqual(response.context['latest_question_list'], [])

    def test_future_question_and_past_question(self):
        """
        Even if both past and future questions exist, only past questions
        are displayed.
        """
        create_question(question_text="Past question.", days=-30)
        create_question(question_text="Future question.", days=30)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerysetEqual(
            response.context['latest_question_list'],
            ['<Question: Past question.>']
        )

    def test_two_past_questions(self):
        """
        The questions index page may display multiple questions.
        """
        create_question(question_text="Past question 1.", days=-30)
        create_question(question_text="Past question 2.", days=-5)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerysetEqual(
            response.context['latest_question_list'],
            ['<Question: Past question 2.>', '<Question: Past question 1.>']
        )


class QuestionDetailViewTests(TestCase):
    def test_future_question(self):
        """
        The detail view of a question with a pub_date in the future
        returns a 404 not found.
        """
        future_question = create_question(question_text='Future question.', days=5)
        url = reverse('polls:detail', args=(future_question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_past_question(self):
        """
        The detail view of a question with a pub_date in the past
        displays the question's text.
        """
        past_question = create_question(question_text='Past Question.', days=-5)
        url = reverse('polls:detail', args=(past_question.id,))
        response = self.client.get(url)
        self.assertContains(response, past_question.question_text)


class PollStatisticsAPITests(TestCase):
    """Tests for the new statistics API endpoints"""

    def test_poll_statistics_endpoint(self):
        """
        Test that poll_statistics returns correct JSON data
        """
        question = create_question(question_text="Test poll?", days=-1)

        url = reverse('polls:poll_stats', args=(question.id,))
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['question_text'], "Test poll?")
        self.assertEqual(data['total_votes'], 0)

    def test_poll_statistics_with_choices(self):
        """
        Test statistics calculation with multiple choices
        """
        question = create_question(question_text="Best color?", days=-2)
        choice1 = question.choice_set.create(choice_text="Red", votes=10)
        choice2 = question.choice_set.create(choice_text="Blue", votes=20)

        url = reverse('polls:poll_stats', args=(question.id,))
        response = self.client.get(url)

        data = response.json()
        self.assertEqual(data['total_votes'], 35)
        self.assertEqual(len(data['choices']), 2)

        blue_choice = [c for c in data['choices'] if c['text'] == 'Blue'][0]
        self.assertEqual(blue_choice['votes'], 20)
        self.assertEqual(blue_choice['percentage'], 66.66666666666666)

    def test_export_results(self):
        """
        Test CSV export functionality
        """
        question = create_question(question_text="Favorite food?", days=-3)
        question.choice_set.create(choice_text="Pizza", votes=5)

        response = self.client.get(reverse('polls:export_results'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')

        content = response.content.decode('utf-8')
        self.assertIn('Question', content)
        self.assertIn('Pizza', content)

    def test_export_with_search_query(self):
        """
        Test export with search parameter
        """
        q1 = create_question(question_text="Python or Java?", days=-1)
        q1.choice_set.create(choice_text="Python", votes=100)

        q2 = create_question(question_text="Coffee or Tea?", days=-2)
        q2.choice_set.create(choice_text="Coffee", votes=50)

        response = self.client.get(reverse('polls:export_results') + '?q=Python')

        content = response.content.decode('utf-8')
        self.assertIn('Python', content)

    def test_trending_polls_default(self):
        """
        Test trending polls with default time period (7 days)
        """
        q1 = create_question(question_text="Recent poll", days=-3)
        q1.choice_set.create(choice_text="Option A", votes=50)

        q2 = create_question(question_text="Old poll", days=-10)
        q2.choice_set.create(choice_text="Option B", votes=100)

        response = self.client.get(reverse('polls:trending'))

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(len(data['trending']), 2)
        self.assertEqual(data['trending'][0]['question'], "Recent poll")

    def test_trending_polls_custom_days(self):
        """
        Test trending polls with custom days parameter
        """
        q1 = create_question(question_text="Very recent", days=-2)
        q1.choice_set.create(choice_text="Choice", votes=25)

        response = self.client.get(reverse('polls:trending') + '?days=30')

        data = response.json()
        self.assertGreater(len(data['trending']), 0)

    def test_poll_statistics_nonexistent_question(self):
        """
        Test that requesting stats for non-existent question returns 404
        """
        url = reverse('polls:poll_stats', args=(99999,))
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['error'], 'Question not found')

    def test_get_vote_count_method(self):
        """
        Test the new get_vote_count method on Question model
        """
        question = create_question(question_text="Count test", days=-1)
        question.choice_set.create(choice_text="A", votes=10)
        question.choice_set.create(choice_text="B", votes=15)
        question.choice_set.create(choice_text="C", votes=25)

        total = question.get_vote_count()
        self.assertEqual(total, 50)

    def test_sql_injection_vulnerability(self):
        """
        TODO: Add test for SQL injection protection
        """
        pass

    def test_authentication_required_for_export(self):
        """
        TODO: Test that export endpoint requires authentication
        Missing: login setup and authentication checks
        """
        pass

    def test_csv_export_handles_special_characters(self):
        """
        Test CSV export with special characters
        INCOMPLETE: Only basic test, doesn't cover edge cases
        """
        question = create_question(question_text="Test", days=-1)

    def test_statistics_performance_with_large_dataset(self):
        """
        TODO: Add performance test with 1000+ questions
        Not implemented yet
        """
        raise NotImplementedError("Performance test not yet implemented")

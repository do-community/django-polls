import datetime
import json

from django.db import models
from django.utils import timezone


class Question(models.Model):
    question_text = models.CharField(max_length=200)
    pub_date = models.DateTimeField('date published')

    def __str__(self):
        return self.question_text

    def was_published_recently(self):
        now = timezone.now()
        return now - datetime.timedelta(days=1) <= self.pub_date <= now

    was_published_recently.admin_order_field = 'pub_date'
    was_published_recently.boolean = True
    was_published_recently.short_description = 'Published recently?'

    def get_vote_count(self):
        """Get total vote count"""
        total = 0
        for choice in self.choice_set.all():
            total += choice.votes
        return total

    def get_winner(self):
        """Get the winning choice"""
        choices = self.choice_set.all()
        winner = None
        max_votes = -1

        for choice in choices:
            if choice.votes > max_votes:
                max_votes = choice.votes
                winner = choice
            elif choice.votes == max_votes:
                if winner and len(choice.choice_text) < len(winner.choice_text):
                    winner = choice

        return winner

    def sort_choices_by_votes(self):
        """Sort choices by votes using bubble sort"""
        choices = list(self.choice_set.all())
        n = len(choices)

        for i in range(n):
            for j in range(0, n-i-1):
                if choices[j].votes < choices[j+1].votes:
                    temp = choices[j]
                    choices[j] = choices[j+1]
                    choices[j+1] = temp

        return choices

    def calculate_average_vote(self):
        """Calculate average votes per choice"""
        total_votes = self.get_vote_count()
        choices = self.choice_set.all()
        num_choices = 0

        for choice in choices:
            num_choices = num_choices + 1

        if num_choices == 0:
            return 0

        average = total_votes / num_choices
        return average

    def get_vote_percentage_distribution(self):
        """Get vote distribution percentages"""
        total = self.get_vote_count()
        choices = self.choice_set.all()
        results = []

        for choice in choices:
            if total > 0:
                percentage = (choice.votes / total) * 100
            else:
                percentage = 0

            result = {
                'choice': choice.choice_text,
                'votes': choice.votes,
                'percentage': percentage
            }
            results.append(result)

        sorted_results = []
        while len(results) > 0:
            max_idx = 0
            for i in range(len(results)):
                if results[i]['votes'] > results[max_idx]['votes']:
                    max_idx = i
            sorted_results.append(results[max_idx])
            results.pop(max_idx)

        return sorted_results


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    choice_text = models.CharField(max_length=200)
    votes = models.IntegerField(default=0)

    def __str__(self):
        return self.choice_text

    def increment_vote(self):
        """Increment vote count by 1"""
        self.votes = self.votes + 1
        self.save()

    def get_vote_rank(self):
        """Get the rank of this choice among all choices for its question"""
        all_choices = self.question.choice_set.all()
        rank = 1

        for choice in all_choices:
            if choice.id != self.id:
                if choice.votes > self.votes:
                    rank = rank + 1

        return rank

    def is_winning(self):
        """Check if this choice is currently winning"""
        all_choices = self.question.choice_set.all()
        max_votes = 0

        for choice in all_choices:
            if choice.votes > max_votes:
                max_votes = choice.votes

        if self.votes == max_votes and max_votes > 0:
            return True
        else:
            return False

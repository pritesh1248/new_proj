from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from .models import Quiz, Question, Answer, UserSubmission, UserAnswer, Event
from .forms import StartQuizForm
from django.views import View
from django.db import transaction
from django.core.management.base import BaseCommand
from myquiz_app.models import Quiz, Question, Answer, Event
from django.utils import timezone
from datetime import timedelta



def home(request):
    quizzes = Quiz.objects.all()[:5]
    events = Event.objects.order_by('date')[:5]
    return render(request, 'myquiz_app/home.html', {'quizzes': quizzes, 'events': events})

def quiz_list(request):
    quizzes = Quiz.objects.all()
    return render(request, 'myquiz_app/quiz_list.html', {'quizzes': quizzes})

def events_list(request):
    events = Event.objects.filter(date__gte=timezone.now()).order_by('date')
    return render(request, 'myquiz_app/events.html', {'events': events})


def quiz_attempt(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    questions = quiz.questions.prefetch_related('answers').all()

    if request.method == 'POST':
        user_name = request.POST.get('user_name', 'Anonymous')
        with transaction.atomic():
            submission = UserSubmission.objects.create(quiz=quiz, user_name=user_name, score=0)
            total_questions = questions.count()
            correct_count = 0
           
            for q in questions:
                key = f'question_{q.id}'
                selected_answer_id = request.POST.get(key)
                selected_answer = None
                is_correct = False
                if selected_answer_id:
                    try:
                        selected_answer = Answer.objects.get(pk=int(selected_answer_id), question=q)
                    except Answer.DoesNotExist:
                        selected_answer = None
         
                if selected_answer and selected_answer.is_correct:
                    is_correct = True
                    correct_count += 1
             
                UserAnswer.objects.create(
                    submission=submission,
                    question=q,
                    answer=selected_answer,
                    is_correct=is_correct
                )
      
            score = (correct_count / total_questions) * 100 if total_questions > 0 else 0
            submission.score = score
            submission.save()
        return redirect('myquiz_app:result', submission_id=submission.id)

    form = StartQuizForm()
    return render(request, 'myquiz_app/quiz_attempt.html', {'quiz': quiz, 'questions': questions, 'form': form})

def result_view(request, submission_id):
    submission = get_object_or_404(UserSubmission, pk=submission_id)
    user_answers = submission.answers.select_related('question', 'answer').all()
    return render(request, 'myquiz_app/result.html', {'submission': submission, 'user_answers': user_answers})

class Command(BaseCommand):
    help = "Seed sample quizzes, questions, answers and events."

    def handle(self, *args, **options):
        Quiz.objects.all().delete()
        Event.objects.all().delete()

        qz = Quiz.objects.create(title="General Knowledge Quiz", description="A short GK quiz.")
        q1 = Question.objects.create(quiz=qz, text="What is the capital of France?", question_type='single')
        Answer.objects.create(question=q1, text='Paris', is_correct=True)
        Answer.objects.create(question=q1, text='London')
        Answer.objects.create(question=q1, text='Rome')

        q2 = Question.objects.create(quiz=qz, text="Which planet is known as the Red Planet?", question_type='single')
        Answer.objects.create(question=q2, text='Mars', is_correct=True)
        Answer.objects.create(question=q2, text='Venus')
        Answer.objects.create(question=q2, text='Jupiter')

        q3 = Question.objects.create(quiz=qz, text="Who wrote 'Hamlet'?", question_type='single')
        Answer.objects.create(question=q3, text='William Shakespeare', is_correct=True)
        Answer.objects.create(question=q3, text='Jane Austen')
        Answer.objects.create(question=q3, text='Charles Dickens')

        
        qz2 = Quiz.objects.create(title="Math Basics", description="Quick arithmetic questions.")
        q21 = Question.objects.create(quiz=qz2, text="2 + 2 = ?", question_type='single')
        Answer.objects.create(question=q21, text='4', is_correct=True)
        Answer.objects.create(question=q21, text='3')
        Answer.objects.create(question=q21, text='5')

        
        now = timezone.now()
        Event.objects.create(title="Django Meetup", description="Local Django enthusiasts meetup.", date=now + timedelta(days=7), location="Community Hall")
        Event.objects.create(title="Hackathon", description="24-hour coding event.", date=now + timedelta(days=14), location="Tech Hub")

        self.stdout.write(self.style.SUCCESS("Seeded sample quizzes and events"))

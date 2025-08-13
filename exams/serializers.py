# exams/serializers.py
from rest_framework import serializers
from .models import Exam, Question, Choice, Submission, Answer

class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ["id", "text", "is_correct"]
        extra_kwargs = {"is_correct": {"write_only": True}}  # hide answers from students

class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True)

    class Meta:
        model = Question
        fields = ["id", "text", "choices"]

class ExamSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True)

    class Meta:
        model = Exam
        fields = ["id", "title", "description", "start_time", "end_time", "questions"]

    def create(self, validated_data):
        questions_data = validated_data.pop("questions", [])
        exam = Exam.objects.create(**validated_data)
        for q in questions_data:
            choices = q.pop("choices", [])
            question = Question.objects.create(exam=exam, **q)
            for c in choices:
                Choice.objects.create(question=question, **c)
        return exam

    def update(self, instance, validated_data):
        # Minimal update: update exam fields only
        for attr, val in validated_data.items():
            if attr != "questions":
                setattr(instance, attr, val)
        instance.save()
        return instance

class AnswerInSerializer(serializers.Serializer):
    question = serializers.IntegerField()
    choice = serializers.IntegerField()

class SubmissionCreateSerializer(serializers.Serializer):
    answers = AnswerInSerializer(many=True)

    def validate(self, data):
        request = self.context["request"]
        exam = self.context["exam"]
        q_ids = set(exam.questions.values_list("id", flat=True))
        for ans in data["answers"]:
            if ans["question"] not in q_ids:
                raise serializers.ValidationError("Answer has question not in this exam.")
        return data

    def create(self, validated_data):
        user = self.context["request"].user
        exam = self.context["exam"]
        submission = Submission.objects.create(exam=exam, student=user, score=0)
        score = 0
        for ans in validated_data["answers"]:
            q_id = ans["question"]
            choice_id = ans["choice"]
            # record answer
            question = Question.objects.get(id=q_id, exam=exam)
            choice = Choice.objects.get(id=choice_id, question=question)
            Answer.objects.create(submission=submission, question=question, choice=choice)
            if choice.is_correct:
                score += 1
        submission.score = score
        submission.save()
        return submission

class SubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ["id", "exam", "student", "submitted_at", "score"]
        read_only_fields = ["student", "submitted_at", "score"]

import random
import time
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods
import json


def generate_question(question_number):
    """Generate a math question based on the question number"""
    # Ensure equal distribution of operations
    operations = ['addition', 'subtraction', 'multiplication', 'division']
    # Distribute operations evenly: 1-3 addition, 4-6 subtraction, 7-8 multiplication, 9-10 division
    operation_index = (question_number - 1) % 4
    operation = operations[operation_index]
    
    if operation == 'addition':
        # 2 digit numbers for easy mental math
        num1 = random.randint(10, 99)
        num2 = random.randint(10, 99)
        question = f"{num1} + {num2}"
        answer = num1 + num2
        
    elif operation == 'subtraction':
        # 2 digit numbers, ensure positive result and easy mental math
        num1 = random.randint(20, 99)
        num2 = random.randint(10, num1 - 5)
        question = f"{num1} - {num2}"
        answer = num1 - num2
        
    elif operation == 'multiplication':
        # Small numbers for easy mental calculation
        num1 = random.randint(2, 15)
        num2 = random.randint(2, 12)
        question = f"{num1} × {num2}"
        answer = num1 * num2
        
    else:  # division
        # Generate division that results in whole numbers or simple decimals
        divisor = random.randint(2, 12)
        # Create problems that divide evenly for simpler mental math
        multiplier = random.randint(2, 15)
        num1 = divisor * multiplier
        question = f"{num1} ÷ {divisor}"
        answer = num1 / divisor
    
    return {
        'question_number': question_number,
        'question': question,
        'answer': answer,
        'operation': operation
    }


@ensure_csrf_cookie
def index(request):
    """Render the main quiz page"""
    return render(request, 'index.html')


@require_http_methods(["POST"])
def start_quiz(request):
    """Initialize a new quiz session"""
    # Generate all 10 questions upfront
    questions = [generate_question(i + 1) for i in range(10)]
    
    # Store questions in session
    request.session['questions'] = questions
    request.session['current_question'] = 0
    request.session['answers'] = []
    
    # Return first question
    return JsonResponse({
        'success': True,
        'question': questions[0],
        'total_questions': 10
    })


@require_http_methods(["POST"])
def submit_answer(request):
    """Submit an answer and get the next question or results"""
    try:
        data = json.loads(request.body)
        user_answer = data.get('answer')
        time_taken = data.get('time_taken')
        
        questions = request.session.get('questions', [])
        current_idx = request.session.get('current_question', 0)
        answers = request.session.get('answers', [])
        
        if not questions or current_idx >= len(questions):
            return JsonResponse({'success': False, 'error': 'Invalid session'}, status=400)
        
        # Store the answer
        current_question = questions[current_idx]
        try:
            user_answer_float = float(user_answer)
        except (ValueError, TypeError):
            user_answer_float = None
        
        correct_answer = current_question['answer']
        is_correct = abs(user_answer_float - correct_answer) < 0.01 if user_answer_float is not None else False
        
        answers.append({
            'question_number': current_question['question_number'],
            'question': current_question['question'],
            'correct_answer': correct_answer,
            'user_answer': user_answer,
            'is_correct': is_correct,
            'time_taken': time_taken
        })
        
        request.session['answers'] = answers
        current_idx += 1
        request.session['current_question'] = current_idx
        
        # Check if quiz is complete
        if current_idx >= len(questions):
            return JsonResponse({
                'success': True,
                'quiz_complete': True,
                'results': answers
            })
        else:
            # Return next question
            return JsonResponse({
                'success': True,
                'quiz_complete': False,
                'question': questions[current_idx],
                'questions_remaining': len(questions) - current_idx
            })
            
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

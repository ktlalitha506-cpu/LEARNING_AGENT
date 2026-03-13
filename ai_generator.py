"""
AI Course Generator and Study Assistant
Uses OpenAI API for dynamic content generation
"""

import os
import json
import openai
from typing import Dict, List, Any

# Set OpenAI API key from environment variable
openai.api_key = os.getenv('OPENAI_API_KEY', 'your-openai-api-key-here')

def generate_course(course_name: str) -> List[Dict[str, Any]]:
    """
    Generate a complete course structure using OpenAI API
    Returns list of modules with subtopics
    """
    if not openai.api_key or openai.api_key == 'your-openai-api-key-here':
        # Fallback to template if no API key
        return _get_template_course(course_name)

    prompt = f"""
    Generate a comprehensive course structure for "{course_name}".

    Create 5 modules that progress from beginner to advanced level.
    Each module should have exactly 3 subtopics.

    For each subtopic, provide:
    - title: Clear, descriptive title
    - content: Detailed explanation (200-300 words) with examples
    - task: Practical assignment for students
    - quiz_question: Multiple choice question
    - quiz_answer: Correct answer

    Format as JSON with this structure:
    [
        {{
            "name": "Module Name",
            "order": 1,
            "subtopics": [
                {{
                    "title": "Subtopic Title",
                    "content": "Detailed content...",
                    "task": "Practical task...",
                    "quiz_question": "Question?",
                    "quiz_answer": "Correct Answer"
                }}
            ]
        }}
    ]
    """

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=3000,
            temperature=0.7
        )

        content = response.choices[0].message.content.strip()
        # Remove markdown code blocks if present
        if content.startswith("```json"):
            content = content[7:]
        if content.endswith("```"):
            content = content[:-3]

        course_data = json.loads(content)
        return course_data

    except Exception as e:
        print(f"OpenAI API error: {e}")
        return _get_template_course(course_name)

def explain_topic(topic: str) -> Dict[str, Any]:
    """
    Explain a topic with examples and simple diagrams
    """
    if not openai.api_key or openai.api_key == 'your-openai-api-key-here':
        return {
            "explanation": f"This is a basic explanation of {topic}. Please set OPENAI_API_KEY for detailed AI explanations.",
            "examples": ["Example 1", "Example 2"],
            "diagram": "Text-based diagram representation"
        }

    prompt = f"""
    Explain the topic "{topic}" in detail for beginners.

    Provide:
    1. Clear explanation (300-500 words)
    2. 3 practical examples
    3. Simple text-based diagram or visualization
    4. Key concepts to remember

    Format as JSON:
    {{
        "explanation": "Detailed explanation...",
        "examples": ["Example 1", "Example 2", "Example 3"],
        "diagram": "Text diagram...",
        "key_concepts": ["Concept 1", "Concept 2"]
    }}
    """

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500,
            temperature=0.7
        )

        content = response.choices[0].message.content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.endswith("```"):
            content = content[:-3]

        return json.loads(content)

    except Exception as e:
        print(f"OpenAI API error: {e}")
        return {
            "explanation": f"Error explaining {topic}. Please try again.",
            "examples": [],
            "diagram": "",
            "key_concepts": []
        }

def chat_with_ai(message: str, context: str = "") -> str:
    """
    AI chatbot for doubt solving
    """
    if not openai.api_key or openai.api_key == 'your-openai-api-key-here':
        return "Please set OPENAI_API_KEY to enable AI chat functionality."

    prompt = f"""
    You are an AI study assistant helping students with their learning.

    Context: {context}

    Student question: {message}

    Provide a clear, helpful answer. If it's a coding question, include examples.
    Keep the response under 500 words.
    """

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800,
            temperature=0.7
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        print(f"OpenAI API error: {e}")
        return "Sorry, I'm having trouble connecting to the AI service. Please try again later."

def generate_study_plan(goal: str) -> Dict[str, Any]:
    """
    Generate a study plan based on goal
    """
    def _normalize_plan(plan: Dict[str, Any]) -> Dict[str, Any]:
        # Ensure the template always contains the expected keys for the UI.
        plan.setdefault('goal', goal)
        plan.setdefault('duration', '7 days')
        plan.setdefault('daily_plan', [
            {
                'day': 1,
                'topic': 'Get started with the basics',
                'activities': ['Review key concepts', 'Practice with a simple example'],
                'assessment': 'Check understanding by explaining key ideas'
            }
        ])
        plan.setdefault('resources', ['Use online tutorials and documentation.'])
        plan.setdefault('tips', ['Stay consistent and review regularly.'])
        return plan

    if not openai.api_key or openai.api_key == 'your-openai-api-key-here':
        return _normalize_plan({
            "goal": goal,
            "plan": "Please set OPENAI_API_KEY for personalized study plans.",
            "duration": "7 days",
            "topics": ["Topic 1", "Topic 2"]
        })

    prompt = f"""
    Create a 7-day study plan for: {goal}

    Include:
    - Daily topics to study
    - Practice activities
    - Assessment methods
    - Resources needed

    Format as JSON:
    {{
        "goal": "{goal}",
        "duration": "7 days",
        "daily_plan": [
            {{
                "day": 1,
                "topic": "Topic name",
                "activities": ["Activity 1", "Activity 2"],
                "assessment": "How to assess progress"
            }}
        ],
        "resources": ["Resource 1", "Resource 2"],
        "tips": ["Tip 1", "Tip 2"]
    }}
    """

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500,
            temperature=0.7
        )

        content = response.choices[0].message.content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.endswith("```"):
            content = content[:-3]

        plan = json.loads(content)
        return _normalize_plan(plan)

    except Exception as e:
        print(f"OpenAI API error: {e}")
        return _normalize_plan({
            "goal": goal,
            "duration": "7 days",
            "daily_plan": [],
            "resources": [],
            "tips": ["Set OPENAI_API_KEY for better plans"]
        })

def process_document_content(content: str) -> Dict[str, Any]:
    """
    Process uploaded document content - summarize and extract key points
    """
    if not openai.api_key or openai.api_key == 'your-openai-api-key-here':
        return {
            "summary": "Document processed (set OPENAI_API_KEY for AI summary)",
            "key_points": ["Point 1", "Point 2"],
            "topics": ["Topic 1"]
        }

    prompt = f"""
    Analyze this document content and provide:

    1. Brief summary (100-200 words)
    2. Key points (5-10 bullet points)
    3. Main topics covered
    4. Study questions based on content

    Document content:
    {content[:2000]}  # Limit content length

    Format as JSON:
    {{
        "summary": "Summary text...",
        "key_points": ["Point 1", "Point 2"],
        "topics": ["Topic 1", "Topic 2"],
        "study_questions": ["Question 1?", "Question 2?"]
    }}
    """

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0.7
        )

        content_response = response.choices[0].message.content.strip()
        if content_response.startswith("```json"):
            content_response = content_response[7:]
        if content_response.endswith("```"):
            content_response = content_response[:-3]

        return json.loads(content_response)

    except Exception as e:
        print(f"OpenAI API error: {e}")
        return {
            "summary": "Error processing document",
            "key_points": [],
            "topics": [],
            "study_questions": []
        }

def _get_template_course(course_name: str) -> List[Dict[str, Any]]:
    """
    Fallback template-based course generation
    """
    # Course content templates for different topics
    COURSE_TEMPLATES = {
        'python': {
            'description': 'Learn Python programming from basics to advanced concepts',
            'modules': [
                {
                    'name': 'Python Basics',
                    'order': 1,
                    'subtopics': [
                        {
                            'title': 'Introduction to Python',
                            'content': '''Python is a high-level, interpreted programming language known for its simplicity and readability.
                            Created by Guido van Rossum in 1991, Python has become one of the most popular programming languages worldwide.

    Key features of Python:
    - Easy to learn and read
    - Highly expressive and powerful
    - Supports multiple programming paradigms
    - Extensive standard library
    - Cross-platform compatibility

    Python is used in web development, data science, artificial intelligence, automation, and many other fields.''',
                            'task': 'Install Python and run your first "Hello, World!" program. Take a screenshot and submit it.',
                            'quiz_question': 'Python was created by which of these programmers?',
                            'quiz_answer': 'Guido van Rossum'
                        },
                        {
                            'title': 'Variables and Data Types',
                            'content': '''Variables are containers for storing data values. Python is dynamically typed, meaning you don't need to declare the type.

    Main Data Types:
    1. Numbers: int, float
    2. Strings: sequence of characters
    3. Lists: ordered collection, mutable
    4. Tuples: ordered collection, immutable
    5. Dictionaries: key-value pairs
    6. Booleans: True or False
    7. Sets: unordered collection of unique items

    Example:
    x = 10              # integer
    name = "Python"     # string
    price = 9.99        # float
    is_active = True    # boolean''',
                            'task': 'Create variables of different data types and print their types using type() function.',
                            'quiz_question': 'Which data type is immutable in Python?',
                            'quiz_answer': 'tuple'
                        },
                        {
                            'title': 'Basic Operations',
                            'content': '''Python supports various mathematical and logical operations.

    Arithmetic Operators:
    + Addition
    - Subtraction
    * Multiplication
    / Division
    // Floor division
    % Modulus
    ** Exponentiation

    Comparison Operators:
    == Equal to
    != Not equal to
    < Less than
    > Greater than
    <= Less than or equal to
    >= Greater than or equal to

    Logical Operators:
    and - True if both are true
    or - True if at least one is true
    not - Negates the boolean value''',
                            'task': 'Write a program that performs various arithmetic operations and comparisons.',
                            'quiz_question': 'What operator is used for floor division in Python?',
                            'quiz_answer': '//'
                        }
                    ]
                },
                {
                    'name': 'Control Flow',
                    'order': 2,
                    'subtopics': [
                        {
                            'title': 'Conditional Statements',
                            'content': '''Conditional statements allow your program to make decisions based on conditions.

    Types of conditions:
    1. if statement: executes code if condition is true
    2. elif statement: else if condition
    3. else statement: executes if all conditions are false

    Example:
    age = 18
    if age >= 18:
        print("You are an adult")
    elif age >= 13:
        print("You are a teenager")
    else:
        print("You are a child")''',
                            'task': 'Write a program that checks if a number is positive, negative, or zero.',
                            'quiz_question': 'What keyword is used for else-if in Python?',
                            'quiz_answer': 'elif'
                        },
                        {
                            'title': 'Loops',
                            'content': '''Loops allow you to execute code multiple times without repetition.

    Types of loops:
    1. for loop: iterates over sequences
    2. while loop: repeats while condition is true
    3. break: exits the loop
    4. continue: skips current iteration
    5. else: executes when loop completes normally

    for loop example:
    for i in range(5):
        print(i)

    while loop example:
    count = 0
    while count < 5:
        print(count)
        count += 1''',
                            'task': 'Write programs using both for and while loops to print numbers 1 to 10.',
                            'quiz_question': 'Which statement is used to exit a loop prematurely?',
                            'quiz_answer': 'break'
                        },
                        {
                            'title': 'Functions',
                            'content': '''Functions are reusable blocks of code that perform specific tasks.

    Key concepts:
    1. def keyword: defines a function
    2. Parameters: inputs to the function
    3. Return statement: sends back a result
    4. Scope: local vs global variables

    Example:
    def greet(name):
        return f"Hello, {name}!"

    result = greet("Alice")
    print(result)  # Output: Hello, Alice!''',
                            'task': 'Create functions for basic calculator operations (add, subtract, multiply, divide).',
                            'quiz_question': 'What keyword is used to define a function in Python?',
                            'quiz_answer': 'def'
                        }
                    ]
                },
                {
                    'name': 'Data Structures',
                    'order': 3,
                    'subtopics': [
                        {
                            'title': 'Lists and Tuples',
                            'content': '''Lists and tuples are sequence data types in Python.

    Lists:
    - Mutable (can be changed)
    - Created with square brackets []
    - Methods: append(), insert(), remove(), pop(), sort()

    Tuples:
    - Immutable (cannot be changed)
    - Created with parentheses ()
    - Faster than read operations

    List operations:
    my_list = [1, 2, 3, 4, 5]
    my_list.append(6)  # [1, 2, 3, 4, 5, 6]
    my_list[2] = 10    # [1, 2, 10, 4, 5, 6]''',
                            'task': 'Create a list and perform various operations like append, insert, remove, and sort.',
                            'quiz_question': 'Which data structure is immutable in Python?',
                            'quiz_answer': 'tuple'
                        },
                        {
                            'title': 'Dictionaries',
                            'content': '''Dictionaries store key-value pairs and are very efficient for lookups.

    Key features:
    - Created with curly braces {}
    - Keys must be immutable (strings, numbers, tuples)
    - Values can be any type
    - Methods: keys(), values(), items(), get()

    Example:
    student = {
        "name": "Alice",
        "age": 20,
        "grade": "A"
    }

    print(student["name"])  # Alice
    student["age"] = 21     # Update value''',
                            'task': 'Create a dictionary to store student information and perform various operations.',
                            'quiz_question': 'What symbol is used to create a dictionary in Python?',
                            'quiz_answer': '{}'
                        },
                        {
                            'title': 'Sets',
                            'content': '''Sets are unordered collections of unique elements.

    Key features:
    - Created with curly braces {} or set() function
    - No duplicate elements allowed
    - Mutable
    - Support mathematical operations: union, intersection, difference

    Example:
    set1 = {1, 2, 3, 4}
    set2 = {3, 4, 5, 6}

    union = set1 | set2        # {1, 2, 3, 4, 5, 6}
    intersection = set1 & set2  # {3, 4}
    difference = set1 - set2    # {1, 2}''',
                            'task': 'Create sets and perform union, intersection, and difference operations.',
                            'quiz_question': 'What does a set automatically remove from its elements?',
                            'quiz_answer': 'duplicates'
                        }
                    ]
                },
                {
                    'name': 'File Handling',
                    'order': 4,
                    'subtopics': [
                        {
                            'title': 'Reading Files',
                            'content': '''Python provides built-in functions for file operations.

    Opening files:
    - open() function with mode parameter
    - Modes: 'r' (read), 'w' (write), 'a' (append), 'r+' (read/write)

    Reading methods:
    - read(): reads entire file
    - readline(): reads one line
    - readlines(): reads all lines into a list

    Example:
    with open('file.txt', 'r') as file:
        content = file.read()
        print(content)''',
                            'task': 'Create a text file and write a program to read its contents.',
                            'quiz_question': 'What mode is used to open a file for reading?',
                            'quiz_answer': 'r'
                        },
                        {
                            'title': 'Writing Files',
                            'content': '''Writing to files allows you to store data permanently.

    Write modes:
    - 'w': overwrites existing content
    - 'a': appends to existing content

    Writing methods:
    - write(): writes a string
    - writelines(): writes a list of strings

    Example:
    with open('output.txt', 'w') as file:
        file.write("Hello, World!")
        file.write("\\nThis is a new line.")''',
                            'task': 'Write a program that creates a file and writes user input to it.',
                            'quiz_question': 'What mode appends content to an existing file?',
                            'quiz_answer': 'a'
                        },
                        {
                            'title': 'Exception Handling',
                            'content': '''Exception handling prevents program crashes when errors occur.

    Key concepts:
    1. try: code that might raise an exception
    2. except: handles the exception
    3. finally: always executes
    4. else: executes if no exception

    Common exceptions:
    - FileNotFoundError: file doesn't exist
    - ValueError: invalid value
    - ZeroDivisionError: division by zero

    Example:
    try:
        result = 10 / 0
    except ZeroDivisionError:
        print("Cannot divide by zero!")
    finally:
        print("Execution completed.")''',
                            'task': 'Write a program that handles file operations with proper exception handling.',
                            'quiz_question': 'Which block always executes in exception handling?',
                            'quiz_answer': 'finally'
                        }
                    ]
                },
                {
                    'name': 'Object-Oriented Programming',
                    'order': 5,
                    'subtopics': [
                        {
                            'title': 'Classes and Objects',
                            'content': '''Classes are blueprints for objects, objects are instances of classes.

    Key concepts:
    - Fields: variables in class
    - Constructors: initialize objects
    - Methods: behaviors
    - this keyword: refers to current object
    - new keyword: creates objects

    Example:
    class Car:
        def __init__(self, brand, model):
            self.brand = brand
            self.model = model

        def display_info(self):
            print(f"{self.brand} {self.model}")

    my_car = Car("Toyota", "Camry")
    my_car.display_info()''',
                            'task': 'Create a Car class with constructor and methods.',
                            'quiz_question': 'What is the blueprint for creating objects called?',
                            'quiz_answer': 'class'
                        },
                        {
                            'title': 'Inheritance',
                            'content': '''Inheritance allows a class to inherit properties and methods from another class.

    Syntax:
    class Child(Parent):
        # additional fields and methods

    Key concepts:
    - super(): calls parent class methods
    - Method overriding: same method signature in child class
    - final keyword: prevents inheritance

    Example:
    class Animal:
        def speak(self):
            pass

    class Dog(Animal):
        def speak(self):
            return "Woof!"

    class Cat(Animal):
        def speak(self):
            return "Meow!"

    dog = Dog()
    print(dog.speak())  # Woof!''',
                            'task': 'Create inheritance hierarchy with method overriding.',
                            'quiz_question': 'What keyword is used for inheritance in Python?',
                            'quiz_answer': 'class Child(Parent):'
                        },
                        {
                            'title': 'Polymorphism',
                            'content': '''Polymorphism allows objects to be treated as instances of their parent class.

    Types:
    1. Method overriding: child class redefines parent method
    2. Method overloading: same method name with different parameters

    Example:
    class Shape:
        def area(self):
            pass

    class Circle(Shape):
        def __init__(self, radius):
            self.radius = radius

        def area(self):
            return 3.14 * self.radius * self.radius

    class Rectangle(Shape):
        def __init__(self, length, width):
            self.length = length
            self.width = width

        def area(self):
            return self.length * self.width

    shapes = [Circle(5), Rectangle(4, 6)]
    for shape in shapes:
        print(shape.area())''',
                            'task': 'Implement polymorphism with different shape classes calculating area.',
                            'quiz_question': 'What allows objects of different classes to be treated uniformly?',
                            'quiz_answer': 'polymorphism'
                        }
                    ]
                }
            ]
        },
        'java': {
            'description': 'Learn Java programming from basics to advanced concepts',
            'modules': [
                {
                    'name': 'Java Basics',
                    'order': 1,
                    'subtopics': [
                        {
                            'title': 'Introduction to Java',
                            'content': '''Java is a high-level, object-oriented programming language developed by Sun Microsystems.

    Key features:
    - Platform independent (Write Once, Run Anywhere)
    - Object-oriented programming
    - Automatic memory management (Garbage Collection)
    - Rich API and extensive libraries
    - Strong type checking

    Java applications run on JVM (Java Virtual Machine).''',
                            'task': 'Install JDK and write your first "Hello, World!" Java program.',
                            'quiz_question': 'What does JVM stand for?',
                            'quiz_answer': 'Java Virtual Machine'
                        },
                        {
                            'title': 'Variables and Data Types',
                            'content': '''Java is statically typed, requiring explicit type declarations.

    Primitive Data Types:
    - byte: 8-bit signed integer
    - short: 16-bit signed integer
    - int: 32-bit signed integer
    - long: 64-bit signed integer
    - float: 32-bit floating point
    - double: 64-bit floating point
    - char: 16-bit Unicode character
    - boolean: true/false

    Example:
    int age = 25;
    double price = 19.99;
    char grade = 'A';
    boolean isStudent = true;''',
                            'task': 'Declare variables of different primitive data types and print their values.',
                            'quiz_question': 'Which data type is used for single characters in Java?',
                            'quiz_answer': 'char'
                        },
                        {
                            'title': 'Operators',
                            'content': '''Java supports various types of operators for different operations.

    Arithmetic Operators: +, -, *, /, %, ++, --
    Relational Operators: ==, !=, >, <, >=, <=
    Logical Operators: &&, ||, !
    Assignment Operators: =, +=, -=, *=, /=, %=
    Bitwise Operators: &, |, ^, ~, <<, >>

    Example:
    int a = 10, b = 20;
    int sum = a + b;        // 30
    boolean result = a < b; // true
    a += 5;                 // a = 15''',
                            'task': 'Write a program demonstrating different types of operators.',
                            'quiz_question': 'What operator is used for logical AND in Java?',
                            'quiz_answer': '&&'
                        }
                    ]
                }
            ]
        },
        'angular': {
            'description': 'Learn Angular framework for building web applications',
            'modules': [
                {
                    'name': 'Angular Basics',
                    'order': 1,
                    'subtopics': [
                        {
                            'title': 'Introduction to Angular',
                            'content': '''Angular is a platform and framework for building single-page client applications using HTML and TypeScript.

    Key features:
    - Component-based architecture
    - Two-way data binding
    - Dependency injection
    - Directives and pipes
    - Services and modules
    - RxJS for reactive programming

    Angular applications are built using TypeScript and follow modular architecture.''',
                            'task': 'Set up Angular development environment and create your first Angular application.',
                            'quiz_question': 'What language is primarily used to write Angular applications?',
                            'quiz_answer': 'TypeScript'
                        }
                    ]
                }
            ]
        }
    }

    # Try to match course name to template
    course_name_lower = course_name.lower()
    for template_name, template_data in COURSE_TEMPLATES.items():
        if template_name in course_name_lower:
            return template_data['modules']

    # Default fallback
    return COURSE_TEMPLATES['python']['modules']

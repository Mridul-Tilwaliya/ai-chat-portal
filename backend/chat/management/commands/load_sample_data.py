"""
Management command to load sample conversation data.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from chat.models import Conversation, Message
from chat.ai_service import ai_service


class Command(BaseCommand):
    help = 'Load sample conversation data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Loading sample conversations...')

        # Sample conversation 1: Travel to Japan
        conv1 = Conversation.objects.create(
            title="Planning a Trip to Japan",
            status="ended",
            summary="Discussed travel plans to Japan including best time to visit, must-see destinations like Tokyo and Kyoto, cultural experiences, and budget considerations.",
            created_at=timezone.now() - timedelta(days=10),
            ended_at=timezone.now() - timedelta(days=10) + timedelta(minutes=30),
            message_count=8,
            duration_seconds=1800
        )

        messages1 = [
            ("user", "I'm planning a trip to Japan. What's the best time to visit?"),
            ("ai", "The best times to visit Japan are during spring (March to May) for cherry blossoms and autumn (September to November) for beautiful foliage. The weather is mild and comfortable during these seasons."),
            ("user", "What are the must-see destinations?"),
            ("ai", "Top destinations include Tokyo for modern culture, Kyoto for traditional temples and gardens, Osaka for food, and Hiroshima for historical significance. Mount Fuji and the Japanese Alps are also popular."),
            ("user", "How much should I budget for a 2-week trip?"),
            ("ai", "For a 2-week trip, budget around $3,000-$5,000 per person including flights, accommodation, food, and activities. Japan can be expensive, but there are budget-friendly options available."),
            ("user", "Any cultural tips I should know?"),
            ("ai", "Important tips: bow when greeting, remove shoes indoors, don't tip (it's considered rude), learn basic phrases, and be respectful at temples and shrines. Also, carry cash as many places don't accept cards."),
        ]

        for sender, content in messages1:
            msg = Message.objects.create(
                conversation=conv1,
                content=content,
                sender=sender,
                created_at=conv1.created_at + timedelta(seconds=messages1.index((sender, content)) * 225)
            )
            # Generate embedding
            embedding = ai_service.generate_embedding(content)
            msg.embedding = embedding
            msg.save()

        # Sample conversation 2: Python Development
        conv2 = Conversation.objects.create(
            title="Python Web Development Best Practices",
            status="ended",
            summary="Conversation about Python web development covering Django vs Flask, REST API design, database optimization, and deployment strategies.",
            created_at=timezone.now() - timedelta(days=5),
            ended_at=timezone.now() - timedelta(days=5) + timedelta(minutes=45),
            message_count=12,
            duration_seconds=2700
        )

        messages2 = [
            ("user", "Should I use Django or Flask for my web application?"),
            ("ai", "Django is better for larger applications with built-in admin, ORM, and many features. Flask is lighter and more flexible for smaller projects. Choose Django if you need rapid development with batteries included."),
            ("user", "How should I design my REST API?"),
            ("ai", "Follow REST principles: use proper HTTP methods (GET, POST, PUT, DELETE), meaningful URLs, status codes, version your API, include pagination, and use JSON for data exchange. Consider using Django REST Framework."),
            ("user", "What about database optimization?"),
            ("ai", "Use database indexing, select_related and prefetch_related for queries, avoid N+1 queries, use connection pooling, and consider caching with Redis. Monitor slow queries and optimize them."),
            ("user", "How do I deploy a Django app?"),
            ("ai", "Common options: Heroku (easiest), AWS (EC2, Elastic Beanstalk), DigitalOcean, or Docker containers. Use environment variables for secrets, set up proper logging, use a production WSGI server like Gunicorn, and configure a reverse proxy like Nginx."),
        ]

        for sender, content in messages2:
            msg = Message.objects.create(
                conversation=conv2,
                content=content,
                sender=sender,
                created_at=conv2.created_at + timedelta(seconds=messages2.index((sender, content)) * 225)
            )
            embedding = ai_service.generate_embedding(content)
            msg.embedding = embedding
            msg.save()

        # Sample conversation 3: Meal Planning
        conv3 = Conversation.objects.create(
            title="Healthy Meal Planning",
            status="ended",
            summary="Discussed meal planning strategies, healthy recipes, grocery shopping tips, and meal prep techniques.",
            created_at=timezone.now() - timedelta(days=2),
            ended_at=timezone.now() - timedelta(days=2) + timedelta(minutes=20),
            message_count=6,
            duration_seconds=1200
        )

        messages3 = [
            ("user", "I want to start meal planning. Where do I begin?"),
            ("ai", "Start by planning meals for the week, creating a shopping list, and setting aside time for meal prep. Choose recipes that use similar ingredients to reduce waste and save money."),
            ("user", "What are some healthy meal prep ideas?"),
            ("ai", "Great options include: grilled chicken with roasted vegetables, quinoa bowls with protein, overnight oats, and pre-cut vegetables for quick cooking. Prepare proteins and grains in bulk, then mix and match throughout the week."),
            ("user", "How can I save time and money?"),
            ("ai", "Buy in bulk, use seasonal produce, cook in batches, freeze leftovers, and plan meals around sales. Prep ingredients on weekends, and use slow cookers or instant pots for easy meals."),
        ]

        for sender, content in messages3:
            msg = Message.objects.create(
                conversation=conv3,
                content=content,
                sender=sender,
                created_at=conv3.created_at + timedelta(seconds=messages3.index((sender, content)) * 200)
            )
            embedding = ai_service.generate_embedding(content)
            msg.embedding = embedding
            msg.save()

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {Conversation.objects.count()} sample conversations')
        )


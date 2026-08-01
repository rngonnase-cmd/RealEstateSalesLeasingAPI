from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from agents.models import AgentProfile
from categories.models import Category
from favorites.models import Favorite
from inquiries.models import Inquiry
from inspections.models import InspectionBooking
from notifications.models import Notification
from properties.models import Property
from reviews.models import Review

User = get_user_model()


class Command(BaseCommand):
    help = "Populate the database with demo data: an admin, an approved agent, a buyer, categories, listings, favorites, inquiries, inspections, reviews, and notifications."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            default="DemoPass123!",
            help="Password to set on every seeded user (default: DemoPass123!)",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        password = options["password"]

        admin = self._get_or_create_user(
            email="admin@demo.local", username="demo_admin", password=password,
            first_name="Ada", last_name="Admin", role=User.Role.ADMIN,
            is_staff=True, is_superuser=True,
        )

        agent_user = self._get_or_create_user(
            email="agent@demo.local", username="demo_agent", password=password,
            first_name="Grace", last_name="Agent", role=User.Role.AGENT,
        )
        agent_profile, _ = AgentProfile.objects.update_or_create(
            user=agent_user,
            defaults=dict(
                agency_name="Grace Realty",
                bio="Approved demo agent for testing every endpoint.",
                license_number="LIC-0001",
                years_of_experience=6,
                status=AgentProfile.Status.APPROVED,
                is_verified_badge=True,
            ),
        )

        buyer = self._get_or_create_user(
            email="buyer@demo.local", username="demo_buyer", password=password,
            first_name="Ben", last_name="Buyer", role=User.Role.USER,
        )

        category, _ = Category.objects.get_or_create(
            name="Apartment", defaults={"description": "Multi-unit residential buildings."}
        )
        Category.objects.get_or_create(
            name="House", defaults={"description": "Standalone residential houses."}
        )

        prop, created = Property.objects.get_or_create(
            title="Sunset Ridge 2-Bedroom Apartment",
            created_by=agent_user,
            defaults=dict(
                description="Bright, newly renovated 2-bedroom apartment with balcony views.",
                price="185000.00",
                property_type=category,
                status=Property.Status.FOR_SALE,
                publish_state=Property.PublishState.PUBLISHED,
                bedrooms=2,
                bathrooms=2,
                square_feet=950,
                address="12 Sunset Ridge Road",
                city="Lagos",
                state="Lagos",
                country="Nigeria",
                amenities=["parking", "gym", "balcony"],
                featured=True,
                is_available=True,
            ),
        )
        second_prop, _ = Property.objects.get_or_create(
            title="Maple Street Family House",
            created_by=agent_user,
            defaults=dict(
                description="Spacious 4-bedroom family house with a private garden.",
                price="420000.00",
                property_type=category,
                status=Property.Status.FOR_RENT,
                publish_state=Property.PublishState.PUBLISHED,
                bedrooms=4,
                bathrooms=3,
                square_feet=2100,
                address="45 Maple Street",
                city="Lagos",
                state="Lagos",
                country="Nigeria",
                amenities=["garden", "garage"],
                is_available=True,
            ),
        )

        Favorite.objects.get_or_create(user=buyer, property=prop)

        if not Inquiry.objects.filter(property=prop, email=buyer.email).exists():
            Inquiry.objects.create(
                property=prop, user=buyer, name="Ben Buyer", email=buyer.email,
                phone_number="+2340000000", message="Is this still available for viewing this week?",
            )

        if not InspectionBooking.objects.filter(property=prop, user=buyer).exists():
            InspectionBooking.objects.create(
                property=prop, user=buyer,
                scheduled_date=timezone.now() + timedelta(days=3),
                notes="Prefer a weekend morning slot.",
            )

        if not Review.objects.filter(user=buyer, property=prop).exists():
            Review.objects.create(user=buyer, property=prop, rating=5, comment="Loved the location and the agent's responsiveness.")

        if not Review.objects.filter(user=buyer, agent=agent_profile).exists():
            Review.objects.create(user=buyer, agent=agent_profile, rating=4, comment="Professional and quick to respond.")

        if not Notification.objects.filter(user=agent_user, title="New inquiry received").exists():
            Notification.objects.create(
                user=agent_user, notification_type=Notification.NotificationType.INQUIRY,
                title="New inquiry received", message=f"You have a new inquiry on {prop.title}.",
            )

        # Bump the featured listing's view count so analytics endpoints have non-zero numbers.
        Property.objects.filter(pk=prop.pk).update(views_count=7)
        Property.objects.filter(pk=second_prop.pk).update(views_count=2)

        self.stdout.write(self.style.SUCCESS("\nDemo data ready. Login credentials (same password for all):\n"))
        self.stdout.write(f"  password : {password}\n")
        self.stdout.write(f"  admin    : {admin.email}")
        self.stdout.write(f"  agent    : {agent_user.email}  (approved, owns 2 listings)")
        self.stdout.write(f"  buyer    : {buyer.email}  (has a favorite, inquiry, inspection, 2 reviews)\n")

    def _get_or_create_user(self, email, username, password, **extra_fields):
        user, was_created = User.objects.get_or_create(
            email=email, defaults={"username": username, **extra_fields, "is_verified": True},
        )
        if was_created:
            user.set_password(password)
            user.save()
        return user

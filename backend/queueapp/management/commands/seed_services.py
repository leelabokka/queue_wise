from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from queueapp.models import Service
from decimal import Decimal

SERVICES = [
("Birth Certificate - New Application","Revenue","Certificates",150,15,False),
("Birth Certificate - Correction","Revenue","Certificates",200,20,False),
("Death Certificate","Revenue","Certificates",100,15,False),
("Marriage Certificate","Revenue","Certificates",250,20,False),
("Income Certificate","Revenue","Certificates",80,15,False),
("Caste Certificate","Revenue","Certificates",80,15,False),
("Residence Certificate","Revenue","Certificates",80,15,False),
("Community Certificate","Revenue","Certificates",80,15,False),
("Driving Licence - Renewal","Transport","Licences",500,20,False),
("Learner Licence","Transport","Licences",200,15,False),
("Duplicate Driving Licence","Transport","Licences",300,15,False),
("Vehicle Registration Renewal","Transport","Licences",600,20,False),
("Property Tax Payment","Municipal","Property & Tax",0,10,False),
("Property Tax Name Change","Municipal","Property & Tax",150,20,False),
("Water Connection Request","Municipal","Property & Tax",250,30,False),
("Trade Licence Renewal","Municipal","Licences",400,20,False),
("Health Card Registration","Health","Health Services",0,15,False),
("Pension Application","Social Welfare","Pension Services",0,20,False),
("Priority Birth Certificate","Revenue","Certificates",300,15,True),
("Priority Licence Renewal","Transport","Licences",800,15,True),
("Priority Property Tax","Municipal","Property & Tax",200,15,True),
("Priority Health Card","Health","Health Services",100,15,True),
("Priority Death Certificate","Revenue","Certificates",250,15,True),
("Priority Learner Licence","Transport","Licences",500,15,True),
]
class Command(BaseCommand):
    help = "Create or update QueueWise service catalogue and optional demo users."
    def add_arguments(self, parser):
        parser.add_argument("--with-demo-users", action="store_true")
    def handle(self, *args, **opts):
        User = get_user_model()
        staff = None
        if opts["with_demo_users"]:
            citizen, created = User.objects.get_or_create(username="Meera", defaults={"user_type":"citizen"})
            if created: citizen.set_password("secret123"); citizen.save()
            staff, created = User.objects.get_or_create(username="Arjun", defaults={"user_type":"staff","counter_name":"Counter 3"})
            if created: staff.set_password("secret123"); staff.save()
            else:
                staff.user_type="staff"; staff.counter_name="Counter 3"; staff.save()
        created_count = updated_count = 0
        for name, dept, cat, fee, duration, priority in SERVICES:
            obj, created = Service.objects.update_or_create(name=name, defaults={
                "department":dept, "category":cat, "fee":Decimal(str(fee)), "duration_minutes":duration,
                "capacity_per_slot":8, "rating":Decimal("4.3"), "description":f"Apply for {name.lower()} at the city services centre.",
                "imageUrl":"/images/service.svg", "mode":"In Person", "is_priority":priority, "counter":staff if priority else None
            })
            created_count += int(created); updated_count += int(not created)
        self.stdout.write(self.style.SUCCESS(f"Services created: {created_count}, Services updated: {updated_count}"))

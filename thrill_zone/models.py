from django.db import models

# Create your models here.
class Registration(models.Model):
    name = models.CharField(max_length=100, default='Anonymous')  # default value
    email = models.EmailField()
    password = models.CharField(max_length=100)

    class Meta:
        db_table = "registration"

class Feedback(models.Model):
    id = models.AutoField(primary_key=True)           
    user_id = models.IntegerField()                   
    rating = models.IntegerField()                  
    comment = models.TextField(blank=True, null=True)
    photo = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField()            

    class Meta:
        db_table = 'feedback'
        managed = False  # keep False because table is manually created

class LostItem(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    photo = models.TextField(blank=True, null=True)  # ✅ just store filename/path as text
    user = models.ForeignKey('Registration', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'lost_items'
        managed = False   

class Comment(models.Model):
    lost_item = models.ForeignKey(LostItem, on_delete=models.CASCADE, related_name="comments")
    text = models.TextField()
    commented_by = models.CharField(max_length=100)  # username directly
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment on {self.lost_item.title} by {self.commented_by}"

    class Meta:
        db_table = 'lost_comments'
        managed = False   


class TicketBooking(models.Model):
    book_id = models.AutoField(primary_key=True)
    user_id = models.IntegerField()
    num_adults = models.IntegerField(default=1)
    num_children = models.IntegerField(default=0)
    food = models.TextField(null=True, blank=True)
    ticket_id = models.TextField()
    delivery_location = models.CharField(max_length=255)
    payment_status = models.CharField(
        max_length=20,
        choices=[('Pending', 'Pending'), ('Paid', 'Paid'), ('Failed', 'Failed')],
        default='Pending'
    )
    booking_date = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    total_amount = models.FloatField(default=0)

    # ✅ New field you added manually to DB
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.ticket_id} ({self.payment_status})"

    class Meta:
        managed = False   # don’t let Django manage this table
        db_table = 'ticket_booking'





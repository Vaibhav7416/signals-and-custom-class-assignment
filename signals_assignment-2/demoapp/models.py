from django.db import models


class Book(models.Model):
    """A simple model. Saving a Book fires the post_save signal,
    which is what all three demonstrations hook into."""
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title

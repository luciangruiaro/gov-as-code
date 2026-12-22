# Feedback / images

Screenshots attached to feedback items, named `YYYY-MM-DD-<id8>-<n>.png`: the item's date, the
first 8 characters of its id, and the picture's number.

`tools/mirrors/feedback.py` copies them as they are and blurs nothing. The app's feedback
button must therefore never capture a screen that shows customer data.

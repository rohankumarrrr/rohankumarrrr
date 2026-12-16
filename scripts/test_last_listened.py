import unittest

from last_listened import parse_track, render

TRACK = "https://open.spotify.com/track/"

PROFANE = [
    ("Fuck My Computer", "Ninajirachi", "5ZbztTcvj6QWWbeYsL4GTa", r"f\*\*\* my computer", "ninajirachi"),
    ("Bitches Ain't Shit", "Dr. Dre, Snoop Dogg", "4hQ6UGyWQIGJ6kSkFlq6ZH", r"b\*\*\*\*\*\* ain't s\*\*\*", "dr. dre, snoop dogg"),
    ("Fuck Tha Police", "N.W.A.", "5OZJflQcQCdZLQjtUudCin", r"f\*\*\* tha police", "n.w.a."),
    ("Niggas In Paris", "JAY-Z, Kanye West", "4Li2WHPkuyCdtmokzW2007", r"n\*\*\*\*\* in paris", "jay-z, kanye west"),
    ("Motherfucker", "Faith No More", "1JwmF3yUrJCaZ2b2Q8xNhV", r"m\*\*\*\*\*\*\*\*\*\*\*", "faith no more"),
    ("No Bullshit", "Chris Brown", "0ZKWmZ1rWpBnMHHZQKHyqR", r"no b\*\*\*\*\*\*\*", "chris brown"),
    ("Fuckin' Perfect", "P!nk", "6ZJsBGLJSsI4EAvkIfZhgV", r"f\*\*\*\*\*' perfect", r"p\!nk"),
    ("Holy Shit", "Father John Misty", "6ShitQ2xLr8VnD4wPkYb0a", r"holy s\*\*\*", "father john misty"),
    ("Dick", "StarBoi3, Doja Cat", "6g3j0RkW8CYnV1nNkJjZoT", r"d\*\*\*", "starboi3, doja cat"),
    ("Queen of Hearts", "Fucked Up", "7nKqWMWbQmLcRHo2QWYbXp", "queen of hearts", r"f\*\*\*\*\* up"),
]

CLEAN = [
    ("Peacock", "Katy Perry"),
    ("All About That Bass", "Meghan Trainor"),
    ("Assassin", "Muse"),
    ("Class Historian", "BRONCHO"),
    ("Titanium", "David Guetta, Sia"),
    ("Massachusetts", "Bee Gees"),
    ("Anarchy in the U.K.", "Sex Pistols"),
    ("Dickens in the Cockpit", "Scunthorpe Shiitake Club"),
    ("A Niggardly Snigger at the Swank Cumbia", "Joe Cocker, Van Dyke Parks"),
]


def line(name, artist, track_id="1jJci4qxiYcOHhQR247rEU"):
    return render(parse_track({"name": name, "artist": artist, "url": TRACK + track_id, "nowPlaying": False}))


class LastListenedLine(unittest.TestCase):
    def test_profanity_is_masked_in_title_and_artist_but_not_the_link(self):
        for name, artist, track_id, title, by in PROFANE:
            with self.subTest(name=name, artist=artist):
                self.assertEqual(line(name, artist, track_id), f"last listened to: [{title}]({TRACK}{track_id}) by {by}")

    def test_clean_words_containing_a_bad_word_stay_unmasked(self):
        for name, artist in CLEAN:
            with self.subTest(name=name, artist=artist):
                self.assertEqual(line(name, artist), f"last listened to: [{name.lower()}]({TRACK}1jJci4qxiYcOHhQR247rEU) by {artist.lower()}")


if __name__ == "__main__":
    unittest.main()

Quick start
===========

Install
-------

.. code-block:: bash

   pip install youversion-bible-client

App key
-------

Create an app at https://platform.youversion.com, accept the license for each
Bible you want, and copy the app key. Pass it to ``Client("...")`` or set:

.. code-block:: bash

   export YOUVERSION_APP_KEY=your_app_key

Reading the Bible
-----------------

.. code-block:: python

   from youversion import Client

   client = Client()

   bibles = client.get_versions("en")          # Bibles your app can use
   bible = client.get_version(3034)            # metadata and copyright
   index = client.get_index(3034)              # every book, chapter and verse
   text = client.get_passage(3034, "JHN.3.16-18")
   html = client.get_passage(3034, "JHN.3", format="html", include_headings=True)

Passage ids use USFM: ``BOOK.chapter.verse``, e.g. ``JHN.3.16``, a range in one
chapter ``JHN.3.16-18``, a chapter ``JHN.3`` or an intro ``GEN.INTRO``. Ranges
can't cross chapters. Always show the Bible's ``copyright`` with its text.

Verse of the day
----------------

.. code-block:: python

   votd = client.get_votd()          # today; or get_votd(25) for day 25
   if votd["image_id"]:
       image = client.get_image(votd["image_id"], size="card")

Search
------

.. code-block:: python

   client.search_verses("love", 3034)             # verse references
   client.search_topics("hope", "en")
   client.search_unified("peace", 3034, "en", fields=["verses", "images"])
   client.get_trending_queries(["en-US", "en"])

Search returns references only. Fetch the text with ``get_passage``. The API
stops paging search results after 99 pages.

Audio, images, videos
---------------------

.. code-block:: python

   audio = client.get_audio_bibles(bible_id=3034)["data"][0]
   chapter = client.get_audio_chapter(audio["id"], "JHN", 3)
   chapter["playback_sources"], chapter["timings"]

   client.get_images(passage_id="JHN.3.16", language_ranges="en")
   client.get_videos(language_ranges="en", page_size=10)

Optional parameters and paging
------------------------------

Required values are positional. Optional query parameters are keyword
arguments named as in the API reference. Lists such as ``fields`` and
``language_ranges`` are sent as ``fields[]`` for you.

List endpoints return ``next_page_token``. ``Client.paginate`` follows it:

.. code-block:: python

   for bible in client.paginate(client.get_versions, "*", fields=["id"]):
       print(bible["id"])

Some list endpoints return ``None`` when there's nothing to show (HTTP 204).

Helpers
-------

.. code-block:: python

   from youversion import parse_usfm_reference, get_adjacent_chapter

   parse_usfm_reference("JHN.3.16-18")
   # UsfmReference(book='JHN', chapter='3', verses=[16, 17, 18])

   books = client.get_index(3034)["books"]
   get_adjacent_chapter(books, "MAL", "4", "next")   # ('MAT', '1')

Errors
------

Any non-2xx response raises :class:`youversion.YouVersionError` with
``status``, ``message`` and ``retry_after`` (set on HTTP 429).

=====  =====================================================
401    Missing or unknown app key
403    Bible not licensed to your app, or permission not granted
404    Unknown id or passage
429    Rate limited. Wait ``retry_after`` seconds
=====  =====================================================

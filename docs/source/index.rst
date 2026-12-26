YouVersion Bible Client
=======================

Python client and CLI for the official `YouVersion Platform API
<https://developers.youversion.com/overview>`_. It mirrors the official
TypeScript SDK (``@youversion/platform-core``) in plain Python with no
dependencies.

.. code-block:: python

   from youversion import Client

   client = Client()  # reads YOUVERSION_APP_KEY
   votd = client.get_votd()
   print(client.get_passage(3034, votd["passage_id"])["content"])

.. toctree::
   :maxdepth: 2

   quickstart
   authentication
   cli
   api

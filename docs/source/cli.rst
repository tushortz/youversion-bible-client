Command line
============

Each ``Client`` method is a command. Set ``YOUVERSION_APP_KEY`` first.
Arguments go in order and options are ``--name=value``. Values that look like
JSON (numbers, ``true``, ``["a","b"]``) are parsed, so lists work too.

.. code-block:: bash

   youversion get_votd
   youversion get_passage 3034 JHN.3.16
   youversion get_passage 3034 JHN.3 --format=html --include_headings=true
   youversion get_versions en --fields='["id","title"]'
   youversion search_verses love 3034 --page_size=5
   youversion --help

Output is JSON, so it pipes into ``jq``:

.. code-block:: bash

   youversion get_versions en | jq '.data[].abbreviation'

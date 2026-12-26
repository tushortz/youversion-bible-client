Sign in with YouVersion
=======================

Highlights, notes and permissions belong to a user, so they need the user's
access token. Get one with the OAuth authorization code flow with PKCE. The
``youversion.auth`` module does each step.

Register your callback URL (e.g. ``http://localhost:8000/callback``) for your
app at https://platform.youversion.com first.

The flow
--------

.. code-block:: python

   from youversion import Client, auth

   sign_in = auth.authorize(
       APP_KEY,
       REDIRECT_URI,
       scopes=["profile", "email", "read_notes", "write_notes"],
       permissions=["highlights"],
   )
   # 1. Send the user's browser to sign_in.url.
   #    Keep sign_in.code_verifier, state and nonce for later.

   # 2. YouVersion redirects to REDIRECT_URI?state=...&granted_permissions=...
   #    Check state, then send the browser to:
   auth.callback_url(state)

   # 3. YouVersion redirects to REDIRECT_URI?code=...&state=...
   tokens = auth.exchange_code(APP_KEY, code, sign_in.code_verifier, REDIRECT_URI)

   user = auth.user_info(tokens["id_token"], sign_in.nonce)  # yvp_id, name, email
   client = Client(APP_KEY, access_token=tokens["access_token"])

`examples/sign_in.py
<https://github.com/tushortz/youversion-bible-client/blob/main/examples/sign_in.py>`_
runs the whole flow with no local server: open the printed URLs in any browser,
approve, and paste the code back. It caches the token and refreshes it on later
runs.

Scopes and permissions
----------------------

========================  ==============================================
``openid``                Always added. Gives you the ID token
``profile``, ``email``    Name, picture and email in the ID token
``read_notes``            ``get_notes``, ``get_note``
``write_notes``           ``create_note``, ``update_note``, ``delete_note``
``highlights``            A permission, not a scope. Pass it in ``permissions``
========================  ==============================================

To ask an already signed-in user for more permissions, use data exchange:

.. code-block:: python

   token = client.create_data_exchange_token(["highlights"])["token"]
   url = client.data_exchange_url(token)  # open it in the user's browser

Refreshing tokens
-----------------

Access tokens expire after ``expires_in`` seconds. Refresh tokens are
single-use, so store the new one each time.

.. code-block:: python

   tokens = auth.refresh_tokens(APP_KEY, tokens["refresh_token"])
   client.access_token = tokens["access_token"]

Use ``yvp_id`` from ``user_info`` as the user's stable id. ``user_info`` doesn't
check the token signature, which is fine for a token you just got from
``exchange_code``. Verify tokens from anywhere else against
https://api.youversion.com/.well-known/jwks.json.

#!/usr/bin/env python3
"""Builds index.html (the Inception study guide) from the real project files.

Usage: python3 build.py <path to the inception repo>
The code shown in the guide is read from the repo, so it always matches it.
"""
import html
import os
import sys

REPO = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
E = html.escape

# ---------------------------------------------------------------- notes
# For each file: (first line, last line, explanation in HTML). Lines not
# covered (blank lines) are left out of the guide.
FILES = [
 ("makefile", "Makefile", "Makefile",
  "The entry point: <code>make</code> builds and starts everything. It only calls Docker Compose and creates the data folders.",
  [(1,1,"Saves the long command in a variable. <code>-f</code> tells Compose where the compose file is, because it lives in <code>srcs/</code>, not next to the Makefile."),
   (3,3,"Where the volumes keep their data on the VM. <code>$(USER)</code> is your Linux username, so this is <code>/home/dpaes-so/data</code> when you run it as <code>dpaes-so</code>. Never run <code>make</code> with <code>sudo</code>: <code>USER</code> would become <code>root</code>."),
   (5,5,"The first target is the default one, so plain <code>make</code> runs <code>up</code>."),
   (7,9,"Creates the two data folders. <code>-p</code> means: no error if they exist, and create parent folders too. They must exist before Compose starts, because the volumes point at them."),
   (10,10,"<code>up</code> creates the network and volumes and starts the containers. <code>--build</code> rebuilds an image if its files changed. <code>-d</code> (detached) runs everything in the background and gives you your terminal back."),
   (12,13,"Stops and removes the containers and the network. Volumes and data stay, so the site survives."),
   (15,15,"<code>clean</code> is just another name for <code>down</code>."),
   (17,18,"<code>fclean</code> first runs <code>clean</code>, then also removes the volumes (<code>-v</code>) and the images Compose built (<code>--rmi all</code>)."),
   (19,19,"Deletes the data on the VM. It needs <code>sudo</code> because those files belong to the container users (<code>mysql</code>, <code>www-data</code>), not to you."),
   (21,21,"Start over: delete everything, then build and start again with an empty site."),
   (23,23,"Tells make these are command names, not files. Without it, a file called <code>up</code> would stop <code>make up</code> from running.")]),

 ("gitignore", ".gitignore", ".gitignore",
  "Keeps credentials out of git. The sheet gives 0 if passwords are in the repository.",
  [(1,3,"Git never tracks <code>srcs/.env</code> (settings) or the <code>secrets/</code> folder (passwords). You create them on each machine: in the evaluation you create them in front of the evaluator.")]),

 ("envexample", ".env.example", "srcs/.env.example",
  "A template. You copy it to <code>srcs/.env</code>. Compose passes these values into the containers (<code>env_file</code>). No passwords in here.",
  [(1,1,"Your domain. nginx puts it in the certificate and WordPress uses it as the site address."),
   (3,4,"The database name and the database user. MariaDB creates them on the first start and WordPress uses them to connect."),
   (6,6,"The site title shown on the website."),
   (7,8,"The administrator. The subject forbids \"admin\" anywhere in this name."),
   (9,10,"The second user, a subscriber. In the evaluation this user writes a comment.")]),

 ("compose", "docker-compose.yml", "srcs/docker-compose.yml",
  "The plan of the whole system: 3 services, 1 network, 2 volumes, 4 secrets. Compose reads it and does the work you would otherwise do with many <code>docker</code> commands.",
  [(1,1,"The project name. Compose puts it in front of what it creates, which is why you see <code>inception_inception</code> (network) and <code>inception_mariadb_data</code> (volume)."),
   (3,3,"Each service becomes one container."),
   (4,4,"The service name. It is also the hostname other containers use to reach it: WordPress connects to <code>mariadb</code>."),
   (5,7,"Build the image yourself from this folder and this Dockerfile. Nothing is pulled ready-made, except <code>debian:bookworm</code>."),
   (8,8,"The name of the built image: the same as the service, as the sheet requires. No tag is given, so Docker labels it <code>latest</code>. The \"no latest\" rule is about base images, and yours (<code>FROM debian:bookworm</code>) has a fixed tag."),
   (9,9,"A fixed container name, so you can type <code>docker exec -it mariadb ...</code>."),
   (10,11,"Loads <code>srcs/.env</code> into the container as environment variables (<code>DB_NAME</code>, <code>DB_USER</code>, ...)."),
   (12,14,"Mounts these two secrets as read-only files: <code>/run/secrets/db_password</code> and <code>/run/secrets/db_root_password</code>. Only services that list a secret get it."),
   (15,16,"The named volume <code>mariadb_data</code> is mounted where MariaDB keeps its databases. The data survives when the container is removed."),
   (17,18,"Joins the private network <code>inception</code>."),
   (19,19,"If the main process crashes (exits with an error), Docker starts the container again. A clean stop (<code>docker stop</code>) is not restarted."),
   (20,25,"Every 2 s Docker runs <code>mariadb-admin ping</code> inside the container. When it answers, the container is <b>healthy</b>. After 30 failures in a row it is <b>unhealthy</b>. Ping succeeds without a password: it only checks that the server answers."),
   (27,38,"Same pattern for WordPress. It gets the database password (to connect) and the two WordPress passwords (to create the users)."),
   (39,40,"The website files live in the named volume <code>wordpress_data</code>."),
   (41,42,"Same network, so <code>mariadb</code> resolves to the MariaDB container."),
   (43,45,"Start WordPress only once MariaDB is <b>healthy</b>, not just started."),
   (46,46,"Restart on crash."),
   (47,52,"Healthy only when PID 1 (the main process) is the PHP-FPM master, whose process title starts with <code>php-fpm: master</code>. That happens only after the setup script finished and ran <code>exec php-fpm8.2 -F</code>. 60 tries leaves time for the first WordPress download."),
   (54,61,"nginx: same build pattern. It reads <code>.env</code> for <code>DOMAIN_NAME</code> (the certificate). It gets no secrets because it needs none."),
   (62,63,"The only published port. <code>\"443:443\"</code> means VM port 443 goes to container port 443. This is the only way in from outside: no other port is open."),
   (64,65,"The same <code>wordpress_data</code> volume, mounted in nginx too, at the same path. nginx serves images and CSS directly and needs the PHP file paths to match what PHP-FPM sees."),
   (66,71,"Same network. It starts only after WordPress is healthy, and restarts on crash."),
   (73,75,"Declares the network. <code>bridge</code> is a private virtual network on the VM. Containers on it can talk to each other by name, and nothing outside can reach them unless a port is published."),
   (77,78,"A comment explaining the next block."),
   (79,85,"A <b>named volume</b> using the <code>local</code> driver with options: <code>type: none</code> + <code>o: bind</code> + <code>device</code> store its data in <code>/home/${USER}/data/mariadb</code> on the VM. It is still a named volume (it shows in <code>docker volume ls</code>), as the subject requires, and <code>docker volume inspect</code> shows that path. Compose takes <code>${USER}</code> from your shell."),
   (86,91,"The same for the website files."),
   (93,101,"Declares the secrets: each name points to a file. Paths are relative to the compose file, so <code>../secrets/</code> is the <code>secrets/</code> folder at the repository root.")]),

 ("nginxdf", "nginx/Dockerfile", "srcs/requirements/nginx/Dockerfile",
  "Builds the nginx image: Debian + nginx + openssl + your config + your start script.",
  [(1,1,"The base image: Debian 12 \"bookworm\". The current stable Debian is 13 (\"trixie\"), so bookworm is the <b>penultimate stable</b> version the subject asks for. This is the only image you don't build yourself."),
   (3,5,"One <code>RUN</code>, so one image layer. It refreshes the package list, installs nginx and openssl (<code>-y</code> answers yes), then deletes the package lists so the image is smaller."),
   (7,7,"Documents that the container listens on 443. It doesn't open anything by itself: <code>ports:</code> in the compose file does that."),
   (9,9,"Your config replaces Debian's default site. nginx loads it through the link <code>/etc/nginx/sites-enabled/default</code>."),
   (10,12,"Copies your start script into the image and makes it executable."),
   (14,14,"The program the container runs when it starts. The JSON form (with brackets) runs it directly, with no extra shell around it.")]),

 ("nginxconf", "nginx.conf", "srcs/requirements/nginx/conf/nginx.conf",
  "How nginx answers: HTTPS on 443, static files from the volume, PHP sent to the wordpress container.",
  [(1,1,"One website (\"virtual server\")."),
   (2,2,"Listen on port 443 with TLS (<code>ssl</code>). Nothing listens on 80, so plain http fails, as the sheet wants."),
   (3,3,"The domain this server answers for."),
   (5,6,"The certificate and its private key, created by <code>setup.sh</code> when the container starts."),
   (7,7,"Only TLS 1.2 and TLS 1.3. Older versions are refused."),
   (9,9,"Where the website files are: the shared <code>wordpress_data</code> volume."),
   (10,10,"For a folder, try <code>index.php</code> first, then <code>index.html</code>."),
   (12,14,"For every request: if the file exists, send it (<code>$uri</code>). If it's a folder, use that (<code>$uri/</code>). Otherwise hand the request to WordPress's <code>index.php</code>, keeping the query (<code>?$args</code>). This makes WordPress's nice links work."),
   (16,16,"For requests ending in <code>.php</code> (a regular expression, <code>~</code>)."),
   (17,17,"Loads the standard list of values PHP needs: method, query string, HTTPS, and so on."),
   (18,18,"The full path of the PHP file to run: <code>/var/www/html</code> + <code>/index.php</code>. It works in the other container because both mount the volume at the same path."),
   (19,19,"Passes the host exactly as the browser sent it, port included. Debian's default drops the port, and WordPress then breaks after a port change."),
   (20,20,"Send the request over FastCGI to PHP-FPM in the <code>wordpress</code> container, port 9000. Docker's network turns the name into the right IP."),
   (21,22,"End of the PHP block, then end of the server.")]),

 ("nginxsh", "nginx/tools/setup.sh", "srcs/requirements/nginx/tools/setup.sh",
  "Runs at every start: makes a certificate, then becomes nginx.",
  [(1,1,"Run this script with <code>sh</code>."),
   (2,2,"<code>-e</code>: stop at the first command that fails. <code>-u</code>: using a variable that isn't set is an error (for example a missing <code>DOMAIN_NAME</code>)."),
   (4,4,"Folder for the certificate."),
   (6,6,"Creates a <b>self-signed</b> certificate. <code>-x509</code>: make a finished certificate, not a request to a certificate authority. <code>-nodes</code>: the key has no password, so nginx can start without anyone typing one. <code>-days 365</code>: valid one year. <code>-newkey rsa:2048</code>: create a new 2048-bit RSA key."),
   (7,8,"Where to write the private key and the certificate."),
   (9,9,"The certificate's name (Common Name) is your domain, given here so openssl asks no questions."),
   (11,11,"<code>exec</code> replaces the script with nginx, so nginx becomes PID 1. <code>daemon off;</code> keeps nginx in the foreground: if it went to the background, PID 1 would end and the container would stop.")]),

 ("wpdf", "wordpress/Dockerfile", "srcs/requirements/wordpress/Dockerfile",
  "Builds the WordPress image: PHP-FPM, the tools to install WordPress, your pool config and start script. No nginx in here, as the sheet checks.",
  [(1,1,"The same base image, Debian 12."),
   (3,7,"Installs <code>php8.2-fpm</code> (runs PHP for nginx; also brings the <code>php</code> command WP-CLI needs), <code>php8.2-mysql</code> (lets PHP talk to MariaDB), <code>php8.2-zip</code> (WP-CLI 3 downloads WordPress as a .zip), <code>mariadb-client</code> (the <code>mariadb</code> command, used to wait for the database), <code>curl</code> (downloads WP-CLI) and <code>ca-certificates</code> (trusts HTTPS sites). <code>--no-install-recommends</code> skips optional extras."),
   (9,12,"Downloads WP-CLI, the command-line tool for WordPress, as <code>/usr/local/bin/wp</code> and makes it executable. <code>-fsSL</code>: fail on HTTP errors, be quiet but show errors, follow redirects."),
   (14,15,"<code>/run/php</code> is where PHP-FPM keeps its runtime files. <code>/var/www/html</code> is the site folder, owned by <code>www-data</code>, the web user."),
   (17,17,"Your pool config replaces the default one."),
   (18,20,"Copies the start script and makes it executable."),
   (22,22,"The default folder for commands in this container, so <code>wp</code> runs in the site folder."),
   (24,24,"Documents port 9000 (PHP-FPM). It isn't published to the VM: only nginx reaches it, over the network."),
   (26,26,"Run the start script when the container starts.")]),

 ("wwwconf", "www.conf", "srcs/requirements/wordpress/conf/www.conf",
  "The PHP-FPM \"pool\": how many PHP workers run and where they listen.",
  [(1,1,"A pool named <code>www</code>."),
   (2,3,"Workers run as the unprivileged user <code>www-data</code>, not root."),
   (5,5,"Listen on TCP port 9000 on every interface. Debian's default is a socket file, which nginx in another container couldn't reach."),
   (7,7,"The number of workers grows and shrinks with traffic."),
   (8,8,"At most 5 workers, so at most 5 PHP requests at the same time."),
   (9,11,"Start with 2 workers, and keep between 1 and 3 idle ones ready."),
   (13,13,"Send what the workers print (PHP errors) to the main log, so <code>docker logs wordpress</code> shows it.")]),

 ("wpsh", "wordpress/tools/setup.sh", "srcs/requirements/wordpress/tools/setup.sh",
  "Runs at every start. On the first start it installs WordPress. Later starts skip each step that is already done. Then it becomes PHP-FPM.",
  [(1,2,"<code>sh</code>, stop on errors, error on unset variables."),
   (4,6,"Reads the three passwords from the secret files into variables. <code>$(cat file)</code> = the file's content."),
   (8,8,"Go to the site folder (the volume)."),
   (10,12,"Wait for the database: try up to 60 times. A limited loop, so it's not one of the infinite loops the sheet forbids."),
   (13,15,"One attempt: connect over the network (<code>--protocol=tcp</code>) to host <code>mariadb</code> as <code>DB_USER</code>, open <code>DB_NAME</code> and run <code>SELECT 1</code>. The password goes in <code>MYSQL_PWD</code>, so it doesn't appear in the command line. <code>&gt;/dev/null 2&gt;&amp;1</code> hides the output."),
   (16,17,"It worked: remember that, and leave the loop."),
   (18,20,"It didn't: wait 1 second and try again."),
   (22,25,"Still no database after 60 tries: print an error and exit with code 1. The container stops with an error, so <code>restart: on-failure</code> starts it again."),
   (27,30,"Only if WordPress isn't downloaded yet (no marker file): download the WordPress files. <code>--force</code> overwrites a half-finished download. <code>--allow-root</code> is needed because WP-CLI refuses to run as root by default. Then create the marker."),
   (32,35,"Only if <code>wp-config.php</code> doesn't exist: create it with the database name, user, password and host <code>mariadb:3306</code>. This is how WordPress finds the database."),
   (37,40,"Only if WordPress isn't installed yet (its tables don't exist): install it with the site address, title and admin account. <code>--skip-email</code>: don't try to send an email. This replaces the WordPress installation page, which the evaluator must never see."),
   (41,44,"By default WordPress hides a user's first comment until the admin approves it. This option publishes comments right away, so the evaluator sees the comment appear."),
   (46,49,"Only if the second user doesn't exist: create them as a <code>subscriber</code>, a role that can comment but can't edit the site."),
   (51,51,"WP-CLI ran as root, so the files belong to root. Give them to <code>www-data</code>, or WordPress can't save uploads."),
   (52,52,"<code>wp-config.php</code> holds the database password: owner can read and write, group can read, others get nothing."),
   (54,55,"<code>exec</code> replaces the script with PHP-FPM, which becomes PID 1. <code>-F</code> keeps it in the foreground. From now on the healthcheck sees <code>php-fpm: master</code>.")]),

 ("dbdf", "mariadb/Dockerfile", "srcs/requirements/mariadb/Dockerfile",
  "Builds the MariaDB image: the database server, your config and start script.",
  [(1,1,"The same base image, Debian 12."),
   (3,4,"Installs the MariaDB server, without optional extras."),
   (5,5,"Deletes the package lists (smaller image) and the database Debian creates while installing. Your script creates a fresh one in the volume on the first start."),
   (6,7,"Recreates the empty data folder and <code>/run/mysqld</code> (for the socket file), owned by the <code>mysql</code> user."),
   (9,9,"Adds your config. MariaDB reads the files in that folder in alphabetical order, so <code>99-</code> is read after Debian's <code>50-server.cnf</code> and your values win."),
   (10,12,"Copies the start script and makes it executable."),
   (14,14,"Documents port 3306. Not published: only WordPress reaches it, over the network."),
   (16,16,"Run the start script when the container starts.")]),

 ("dbconf", "99-inception.cnf", "srcs/requirements/mariadb/conf/99-inception.cnf",
  "Server settings.",
  [(1,1,"Settings for the server program (<code>mysqld</code>/<code>mariadbd</code>)."),
   (2,2,"Where databases are stored: the volume."),
   (3,3,"The socket file for connections from inside the container, like the healthcheck and <code>docker exec ... mariadb</code>."),
   (4,4,"Accept network connections from anywhere. Debian's default is <code>127.0.0.1</code> (only from inside the container), and then WordPress, in another container, couldn't connect. This is the most important line."),
   (5,5,"The TCP port.")]),

 ("dbsh", "mariadb/tools/setup.sh", "srcs/requirements/mariadb/tools/setup.sh",
  "Runs at every start. On the first start it creates the database and users. Then it becomes the MariaDB server.",
  [(1,2,"<code>sh</code>, stop on errors, error on unset variables."),
   (4,5,"Makes sure the folders exist and belong to <code>mysql</code>. The volume folder on the VM was created by you, so it may belong to your user."),
   (7,7,"First start only: the marker file doesn't exist yet."),
   (8,9,"Reads the two passwords from the secret files."),
   (11,11,"Creates MariaDB's system tables (users, permissions) in the data folder. <code>--skip-test-db</code>: no <code>test</code> database and no anonymous users. Without it, an anonymous user would block <code>-u wp_user</code> logins from inside the container."),
   (13,13,"Runs the server in <b>bootstrap</b> mode: it reads SQL from its input, runs it, and exits. No network, and nothing is left running in the background. <code>&lt;&lt;SQL ... SQL</code> (a heredoc) feeds it the lines below. The shell replaces each <code>${...}</code> with its value first."),
   (14,14,"Loads the permission tables. In bootstrap mode this is needed before creating users."),
   (15,15,"Creates the WordPress database. <code>\\`</code> is a backtick protected from the shell, so the SQL gets <code>`wordpress`</code>."),
   (16,16,"Creates the user. <code>'%'</code> means it may connect from any host, which it needs because WordPress runs in another container."),
   (17,17,"Gives that user every permission, but only on its own database (<code>wordpress.*</code>)."),
   (18,18,"Gives root a password. Without it, root could log in through the socket with no password."),
   (19,19,"End of the SQL."),
   (21,23,"Creates the marker, so the next start skips all of this, and prints a message. <code>fi</code> ends the first-start block."),
   (25,25,"<code>exec</code> replaces the script with the real server (PID 1), running as user <code>mysql</code>, with the settings from <code>99-inception.cnf</code>. It stays in the foreground by default.")]),
]


def file_section(fid, short, path, intro, notes):
    with open(os.path.join(REPO, path)) as f:
        lines = f.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    rows = []
    covered = set()
    for a, b, note in notes:
        code = "\n".join(
            f'<span class="n">{i}</span>{E(lines[i-1]) if lines[i-1] else " "}'
            for i in range(a, b + 1))
        rows.append(f'<div class="row"><pre><code>{code}</code></pre><p>{note}</p></div>')
        covered.update(range(a, b + 1))
    missing = [i for i in range(1, len(lines) + 1) if i not in covered and lines[i-1].strip()]
    if missing:
        raise SystemExit(f"{path}: lines without a note: {missing}")
    return (f'<article class="file" id="f-{fid}"><h3>{E(short)} <span class="path">{E(path)}</span></h3>'
            f'<p class="intro">{intro}</p>{"".join(rows)}</article>')


with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")) as f:
    page = f.read()
# Each file section goes where the template has <!--FILE:id-->.
for fdef in FILES:
    mark = f"<!--FILE:{fdef[0]}-->"
    if page.count(mark) != 1:
        raise SystemExit(f"template must contain {mark} exactly once")
    page = page.replace(mark, file_section(*fdef))
if "<!--FILE:" in page:
    raise SystemExit("template has a FILE placeholder with no matching file")
with open(OUT, "w") as f:
    f.write(page)
print("wrote", OUT, len(page), "bytes")

# print.html: the same page for the PDF, light theme and every answer open.
printed = page.replace('<html lang="en">', '<html lang="en" data-theme="light">', 1)
printed = printed.replace("<details>", "<details open>")
PRINT_OUT = os.path.join(os.path.dirname(OUT), "print.html")
with open(PRINT_OUT, "w") as f:
    f.write(printed)
print("wrote", PRINT_OUT)

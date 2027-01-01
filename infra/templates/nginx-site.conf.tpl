# Al Nawawi Centre - Nginx site configuration (HTTP only, pre-certificate).
# Generated from infra/templates/nginx-site.conf.tpl - do not edit on the server.

server {
    listen 80;
    listen [::]:80;
    server_name __DOMAIN__;

    root __SITE_ROOT__;
    index index.php index.html;

    access_log /var/log/nginx/alnawawi.access.log;
    error_log  /var/log/nginx/alnawawi.error.log;

    # Let's Encrypt HTTP-01 challenge
    location ^~ /.well-known/acme-challenge/ {
        root __LETSENCRYPT_WEBROOT__;
        try_files $uri =404;
    }

    # Hide sensitive / unnecessary files
    location ~ /\.(?!well-known) { deny all; }
    location = /xmlrpc.php { deny all; }
    location ~* ^/(wp-config\.php|readme\.html|license\.txt|wp-cli\.yml)$ { deny all; }
    location ~* ^/wp-content/uploads/.*\.(php|phtml|phar)$ { deny all; }

    # Friendly redirects from the old alnawawicentre.org.au page URLs.
    location = /our-team/ { return 301 /about/our-team/; }
    location = /imam-nawawi-shariah-college/ { return 301 /about/shariah-college/; }
    location = /nawawi-institute-for-islamic-thought/ { return 301 /about/institute/; }
    location = /women-and-the-nawawi-centre/ { return 301 /about/women/; }
    location = /empowering-youth/ { return 301 /about/youth/; }

    location / {
        try_files $uri $uri/ /index.php?$args;
    }

    # Brute-force protection on the WordPress login form.
    location = /wp-login.php {
        limit_req zone=alnawawi_login burst=10 nodelay;
        include snippets/fastcgi-php.conf;
        fastcgi_pass unix:__PHP_SOCK__;
        fastcgi_read_timeout 300s;
    }

    location ~ \.php$ {
        include snippets/fastcgi-php.conf;
        fastcgi_pass unix:__PHP_SOCK__;
        fastcgi_read_timeout 300s;
    }

    location ~* \.(?:css|js|jpg|jpeg|png|gif|ico|svg|webp|avif|woff2?)$ {
        expires 30d;
        access_log off;
        try_files $uri =404;
    }
}

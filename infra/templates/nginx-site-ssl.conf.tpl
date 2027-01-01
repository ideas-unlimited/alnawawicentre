# Al Nawawi Centre - Nginx site configuration (HTTPS).
# Generated from infra/templates/nginx-site-ssl.conf.tpl - do not edit on the server.

# Redirect all plain HTTP traffic to HTTPS, except the ACME challenge.
server {
    listen 80;
    listen [::]:80;
    server_name __DOMAIN__;

    location ^~ /.well-known/acme-challenge/ {
        root __LETSENCRYPT_WEBROOT__;
        try_files $uri =404;
    }

    location / {
        return 301 https://$host$request_uri;
    }
}

server {
    listen 443 ssl;
    listen [::]:443 ssl;
    http2 on;
    server_name __DOMAIN__;

    root __SITE_ROOT__;
    index index.php index.html;

    access_log /var/log/nginx/alnawawi.access.log;
    error_log  /var/log/nginx/alnawawi.error.log;

    # TLS (certificate managed by certbot / Let's Encrypt)
    ssl_certificate     /etc/letsencrypt/live/__DOMAIN__/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/__DOMAIN__/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 1d;
    ssl_session_tickets off;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Permissions-Policy "geolocation=(), microphone=(), camera=()" always;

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

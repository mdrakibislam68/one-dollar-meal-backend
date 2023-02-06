server {
      listen 80;
      listen [::]:80;
      server_name api.noshquad.com;

      location / {
        proxy_pass http://localhost:8000; #whatever port your app runs on
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
      }

    location /static/ {
        autoindex on;
        #alias  /var/lib/docker/volumes/dream-backend_static/_data/;
        alias /var/www/static/;
    }
}


server {
    listen 80;
    listen [::]:80;
    server_name noshquad.com www.noshquad.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header Host $host;
        proxy_redirect off;
    }
}
sudo certbot --nginx -d noshquad.com -d www.noshquad.com -d api.noshquad.com -d www.api.noshquad.com


sudo certbot --nginx -d api.noshquad.com -d noshquad.com -d www.noshquad.com
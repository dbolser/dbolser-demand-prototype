#Example configuration of nginx for demo

# [1] - Create a new Nginx configuration file:

sudo nano /etc/nginx/sites-available/my-app


# [2] - Configeration:

server {
    listen 80;
    # Replace with your Public IP or Domain if you have one
    server_name _; 

    # 1. Serve Static Frontend Files
    location / {
        root /home/ubuntu/demand/frontend;
        index index.html;
        try_files $uri $uri/ =404;
    }

    # 2. Proxy API Requests to FastAPI
    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# [3] - Restart and configure nginx

# Link the config to sites-enabled
sudo ln -s /etc/nginx/sites-available/my-app /etc/nginx/sites-enabled/

# Remove default nginx config to avoid conflicts
sudo rm /etc/nginx/sites-enabled/default

# Test config for errors
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
# screen
screen -ls
create: screen -S s1
detach: Ctrl + A, then D
re-attach: screen -r s1 
exit: exit or Ctrl + D
delete: screen -S s1 -X quit


# OS info
uname -a
lsb_release -a
# disk space
df -h
# ram info
free -h
# cpu info
lscpu
# gpu info
nvidia-smi

### git




# Django
python manage.py makemigrations
python manage.py migrate

python manage.py runserver

python manage.py runserver 1313

sudo kill -9 `sudo lsof -t -i:1313`

## Docker
docker build -t state-farm-logit .
docker run -it -p 1313:1313 state-farm-logit

# delete all containers
sudo docker rm -v -f $(sudo docker ps -qa)
# delete all images
sudo docker rmi -f $(sudo docker images -aq)




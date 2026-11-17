1) Команда на запуск чата в терминале: \
   npx wscat -c ws://127.0.0.1:8000/chat/ws/{name} 


2) Команда на запуск чата в браузере: \
const socket = new WebSocket('ws://127.0.0.1:8000/chat/ws/{name}'); \
дождаться открытия соединения \
и ввести: socket.send('message')
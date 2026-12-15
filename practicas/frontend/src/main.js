import {createApp} from 'vue'
import {createPinia} from 'pinia'
import {createRouter,createWebHashHistory} from 'vue-router'
import App from './App.vue'
import Bookings from './booking/presentation/Bookings.vue'
const router=createRouter({history:createWebHashHistory(),routes:[{path:'/',redirect:'/bookings'},{path:'/bookings',component:Bookings}]})
createApp(App).use(createPinia()).use(router).mount('#app')

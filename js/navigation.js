/* ================= NAVIGATION SYSTEM ================= */


const navGroup = document.querySelector(".nav-group");

const navToggle = document.querySelector(".nav-group .nav-item");

let navOpen = false;



if(navGroup && navToggle){


navToggle.addEventListener(

"click",

(event)=>{


event.stopPropagation();


navOpen = !navOpen;


navGroup.classList.toggle(

"open",

navOpen

);


}

);


}





document.querySelectorAll(".dropdown a")

.forEach(item=>{


item.addEventListener(

"click",

()=>{


navOpen=false;


if(navGroup){

navGroup.classList.remove("open");

}


}

);


});






if(document.body){

document.body.addEventListener(

"click",

()=>{


navOpen=false;


if(navGroup){

navGroup.classList.remove("open");

}


}

);
}

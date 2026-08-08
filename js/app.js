/* ================= CORE ================= */


const scenes = document.querySelectorAll(".scene");

const navItems = document.querySelectorAll(".nav-item[data-state]");

const dropdownItems = document.querySelectorAll(".drop-item");

const group = document.querySelector(".nav-group");

const flagshipSections = document.querySelectorAll(".flagship-section");


let open = false;





/* ================= FLAGSHIP ================= */


const flagshipObserver = new IntersectionObserver(

(entries)=>{


entries.forEach(entry=>{


if(entry.isIntersecting){


entry.target.classList.add("active");


}else{


entry.target.classList.remove("active");


}


});


},


{

threshold:.45

}


);



flagshipSections.forEach(section=>{


flagshipObserver.observe(section);


});









/* ================= ABOUT ================= */

const aboutScroll = document.querySelector(".about-scroll");
const aboutSections = document.querySelectorAll(".about-section");

const aboutObserver = new IntersectionObserver(
(entries)=>{
    entries.forEach(entry=>{
        if(entry.isIntersecting){
            entry.target.classList.add("active");
        }else{
            entry.target.classList.remove("active");
        }
    });
},
{
    root: aboutScroll,
    threshold:.45
}
);

aboutSections.forEach(section=>{
    aboutObserver.observe(section);
});


/* ================= RENDER ================= */


function render(state){


scenes.forEach(scene=>{


scene.classList.toggle(

"active",

scene.dataset.state===state

);


});



navItems.forEach(nav=>{


nav.classList.toggle(

"active",

nav.dataset.state===state

);


});


}







/* ================= NAV ================= */


navItems.forEach(item=>{


item.addEventListener(

"click",

()=>{


render(item.dataset.state);


}

);


});







/* ================= DROPDOWN ================= */


group.addEventListener(

"click",

(event)=>{


event.stopPropagation();


open=!open;


group.classList.toggle(

"open",

open

);


}

);







document.body.addEventListener(

"click",

()=>{


open=false;


group.classList.remove("open");


}

);







/* ================= INIT ================= */


const initialState = window.location.hash.replace("#", "") || "home";

render(initialState);
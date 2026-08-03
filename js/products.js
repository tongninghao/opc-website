/* =========================
   PRODUCTS EXPERIENCE
   FINAL VERSION
   ========================= */


const scenes = document.querySelectorAll(
    ".product-scene"
);



/*
  可重复触发动画
  进入 viewport:
  active

  离开 viewport:
  remove active
*/


const observer = new IntersectionObserver(

(entries)=>{


entries.forEach(entry=>{


    if(entry.isIntersecting){


        entry.target.classList.add(
            "active"
        );


    }else{


        entry.target.classList.remove(
            "active"
        );


    }


});


},

{

threshold:0.35

}

);





scenes.forEach(scene=>{


    observer.observe(scene);


});





/* =========================
   产品悬浮重新触发
   ========================= */


const showcase = document.querySelector(
    ".product-showcase"
);



if(showcase){


const foods = showcase.querySelectorAll(
    ".food"
);



showcase.addEventListener(
"transitionend",
()=>{

foods.forEach(food=>{

    food.style.animationPlayState =
    "running";

});

}

);



}
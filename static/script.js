// ======================
// LOGIN
// ======================

const loginForm = document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener("submit", async function(e){

        e.preventDefault();

        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;

        try{

            const response = await fetch("http://127.0.0.1:5000/api/login",{

                method:"POST",

                headers:{
                    "Content-Type":"application/json"
                },

                credentials:"include",

                body:JSON.stringify({
                    email:email,
                    password:password
                })

            });

            const data = await response.json();

            if(data.status==="success"){

                alert("Login Successful!");

                window.location.href="dashboard.html";

            }else{

                document.getElementById("message").innerHTML = data.message;

            }

        }catch(error){

            document.getElementById("message").innerHTML = "Cannot connect to the server.";

        }

    });

}

// ======================
// MODAL
// ======================

function openModal() {
    document.getElementById("learnMoreModal").style.display = "flex";
}

function closeModal() {
    document.getElementById("learnMoreModal").style.display = "none";
}

window.onclick = function(event) {
    const modal = document.getElementById("learnMoreModal");
    if (modal && event.target === modal) {
        modal.style.display = "none";
    }
};
document.getElementById("loginForm")?.addEventListener("submit", async function(e){

    e.preventDefault();

    let email=document.getElementById("email").value;
    let password=document.getElementById("password").value;


    let response=await fetch("/api/login",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        credentials:"include",

        body:JSON.stringify({
            email,
            password
        })

    });


    let data=await response.json();


    if(data.status==="success"){

        alert("Login Successful");

        window.location.href="/dashboard";

    }

    else{

        document.getElementById("message").innerHTML=data.message;

    }

});
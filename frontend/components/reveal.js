ScrollReveal().reveal("section:not(.hero), main > form, .reveal", {
    origin: "left",
    duration: 1500,
    distance: "20%"
});

ScrollReveal().reveal(".hero > div", {
    distance: "0px",
    duration: 1500,
    delay: 200,
    interval: 300
});

ScrollReveal().reveal("#footer", {
    origin: "bottom",
    duration: 1500,
    distance: "40px"
});
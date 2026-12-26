// Ка-226Т. Учебная компоновка, мм. Не применять для изготовления.
// X к консоли, Y к оси кабины, Z вверх. Начало X на свободном крае.
$fn=80;
B1=260; // 260 по ПЗ, 300 для проверки зазора
H=411;  // 341...439 от пола
Xo=90;  // 80...136 в локальных координатах
flange=true;
assert(Xo>=80 && Xo<=136 && H>=341 && H<=439);
module plate(x0,L,W,h){
 difference(){
  translate([x0,-W/2,0]) cube([L,W,h]);
  for(i=[-70,70], j=[-65,65])
   translate([Xo+i,j,-1]) cylinder(h=h+2,d=6.6);
  translate([Xo,0,-1]) cylinder(h=h+2,d=26);
 }
}
module cheek(y){
 translate([0,y,0]) rotate([90,0,0]) linear_extrude(4)
 polygon([[36,-6],[284,-6],[284,-84]]);
}
translate([0,B1,H]){
 color("LightSteelBlue") translate([0,0,-6]) plate(0,290,160,6);
 color("Teal") for(y=[-46,50]) cheek(y);
 color("LightSlateGray") translate([284,-80,-98]) cube([6,160,92]);
 if(flange) color("Orange",0.6) plate(Xo-80,160,150,10);
}
// Адаптер показан условно, места присоединения к каркасу не заданы.
color("SlateGray") translate([290,165,233]) cube([6,225,230]);

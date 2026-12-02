/* ---- tools/lib/planets.js: where the planets are (one shared copy) ----
   Source: E. M. Standish and J. G. Williams (JPL), "Approximate Positions of the Planets":
   Keplerian elements and rates of Table 2a (valid 3000 BC to AD 3000), plus the extra mean-anomaly
   terms b, c, s, f of Table 2b for Jupiter to Neptune. https://ssd.jpl.nasa.gov/planets/approx_pos.html
   EL[name] = [[a AU, e, I°, L°, long. perihelion°, node°], [the same per Julian century], (b, c, s, f)].
   Accuracy: JPL's own error table for this span is on that page (worst for the outer planets); for the
   bright planets the error is far below a degree, and each page's checks table compares results with
   published positions. Kepler's equation is solved with 20 Newton steps.
   Gives: EL · helio(name,jd) heliocentric ecliptic x,y,z (AU, J2000 ecliptic) · eclToEq(v) ecliptic to
   equatorial (mean obliquity 23.4393°) · radec(v) {ra, dec (radians), r} · MAGF[name](r,d,phase°)
   apparent magnitude (Mercury to Saturn) · planet(name,jd) geocentric {ra, dec, r, mag}.
   jd = Julian Date (TT; UT is close enough here). Self-contained: needs nothing from the page.
   Used by: tonight.html, tonight.hi.html, kundli.html, kundli.hi.html, jupiter-moons.html, bhaskara.html,
   clues-in-old-books.html, solar-system-lab.html, solar-system-lab.hi.html; build_site.py and
   tools/make_index.py also paste it into me.html, aaj.html and the home page's Today strip. */
const EL={mercury:[[0.38709843,0.20563661,7.00559432,252.25166724,77.45771895,48.33961819],[0,0.00002123,-0.00590158,149472.67486623,0.15940013,-0.12214182]],
 venus:[[0.72332102,0.00676399,3.39777545,181.97970850,131.76755713,76.67261496],[-0.00000026,-0.00005107,0.00043494,58517.81560260,0.05679648,-0.27274174]],
 earth:[[1.00000018,0.01673163,-0.00054346,100.46691572,102.93005885,-5.11260389],[-0.00000003,-0.00003661,-0.01337178,35999.37306329,0.31795260,-0.24123856]],
 mars:[[1.52371243,0.09336511,1.85181869,-4.56813164,-23.91744784,49.71320984],[0.00000097,0.00009149,-0.00724757,19140.29934243,0.45223625,-0.26852431]],
 jupiter:[[5.20248019,0.04853590,1.29861416,34.33479152,14.27495244,100.29282654],[-0.00002864,0.00018026,-0.00322699,3034.90371757,0.18199196,0.13024619],[-0.00012452,0.06064060,-0.35635438,38.35125000]],
 saturn:[[9.54149883,0.05550825,2.49424102,50.07571329,92.86136063,113.63998702],[-0.00003065,-0.00032044,0.00451969,1222.11494724,0.54179478,-0.25015002],[0.00025899,-0.13434469,0.87320147,38.35125000]],
 uranus:[[19.18797948,0.04685740,0.77298127,314.20276625,172.43404441,73.96250215],[-0.00020455,-0.00001550,-0.00180155,428.49512595,0.09266985,0.05739699],[0.00058331,-0.97731848,0.17689245,7.67025000]],
 neptune:[[30.06952752,0.00895439,1.77005520,304.22289287,46.68158724,131.78635853],[0.00006447,0.00000818,0.00022400,218.46515314,0.01009938,-0.00606302],[-0.00041348,0.68346318,-0.10162547,7.67025000]]};
function helio(name,jd){const R=Math.PI/180,[b,r,x]=EL[name],T=(jd-2451545)/36525,[a,e,I,L,wb,O]=b.map((v,i)=>v+r[i]*T);let M=L-wb;if(x)M+=x[0]*T*T+x[1]*Math.cos(x[3]*T*R)+x[2]*Math.sin(x[3]*T*R);M=(((M+180)%360)+360)%360-180;
  const es=e/R;let E=M+es*Math.sin(M*R);for(let k=0;k<20;k++)E+=(M-(E-es*Math.sin(E*R)))/(1-e*Math.cos(E*R));const w=wb-O,xp=a*(Math.cos(E*R)-e),yp=a*Math.sqrt(1-e*e)*Math.sin(E*R),cw=Math.cos(w*R),sw=Math.sin(w*R),cO=Math.cos(O*R),sO=Math.sin(O*R),cI=Math.cos(I*R),sI=Math.sin(I*R);
  return [(cw*cO-sw*sO*cI)*xp+(-sw*cO-cw*sO*cI)*yp,(cw*sO+sw*cO*cI)*xp+(-sw*sO+cw*cO*cI)*yp,(sw*sI*xp+cw*sI*yp)]}
const eclToEq=([x,y,z])=>{const ob=23.4393*(Math.PI/180);return [x,y*Math.cos(ob)-z*Math.sin(ob),y*Math.sin(ob)+z*Math.cos(ob)]};
const radec=v=>{const r=Math.hypot(...v);return {ra:Math.atan2(v[1],v[0]),dec:Math.asin(v[2]/r),r}};
const MAGF={mercury:(r,d,a)=>-0.6+5*Math.log10(r*d)+0.0498*a-0.000488*a*a+0.000003*a*a*a,venus:(r,d,a)=>-4.47+5*Math.log10(r*d)+0.0103*a+0.000057*a*a,mars:(r,d,a)=>-1.6+5*Math.log10(r*d)+0.016*a,jupiter:(r,d,a)=>-9.4+5*Math.log10(r*d)+0.005*a,saturn:(r,d,a)=>-8.9+5*Math.log10(r*d)};
function planet(name,jd){const p=helio(name,jd),e=helio('earth',jd),g=[p[0]-e[0],p[1]-e[1],p[2]-e[2]],r=Math.hypot(...p),d=Math.hypot(...g),re=Math.hypot(...e),pa=Math.acos(Math.max(-1,Math.min(1,(r*r+d*d-re*re)/(2*r*d))))/(Math.PI/180);return {...radec(eclToEq(g)),mag:MAGF[name](r,d,pa)}}

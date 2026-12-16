"""Manually specified relations. No text prompts, responses or example corpus.
Each row is also available in reverse through the same binding weights.
Only single-token names are represented by the current grammar.
"""
COUNTRIES="""
france paris europe
italy rome europe
germany berlin europe
spain madrid europe
portugal lisbon europe
austria vienna europe
switzerland bern europe
belgium brussels europe
netherlands amsterdam europe
poland warsaw europe
hungary budapest europe
greece athens europe
ireland dublin europe
england london europe
uk london europe
norway oslo europe
sweden stockholm europe
finland helsinki europe
denmark copenhagen europe
iceland reykjavik europe
czechia prague europe
romania bucharest europe
bulgaria sofia europe
ukraine kyiv europe
croatia zagreb europe
serbia belgrade europe
slovakia bratislava europe
slovenia ljubljana europe
estonia tallinn europe
latvia riga europe
lithuania vilnius europe
albania tirana europe
japan tokyo asia
china beijing asia
thailand bangkok asia
vietnam hanoi asia
nepal kathmandu asia
pakistan islamabad asia
bangladesh dhaka asia
philippines manila asia
iraq baghdad asia
iran tehran asia
jordan amman asia
lebanon beirut asia
qatar doha asia
mongolia ulaanbaatar asia
canada ottawa america
usa washington america
cuba havana america
jamaica kingston america
brazil brasilia america
peru lima america
colombia bogota america
chile santiago america
ecuador quito america
venezuela caracas america
uruguay montevideo america
paraguay asuncion america
egypt cairo africa
kenya nairobi africa

nigeria abuja africa
ghana accra africa
morocco rabat africa
tunisia tunis africa
uganda kampala africa
algeria algiers africa
senegal dakar africa
rwanda kigali africa
zimbabwe harare africa
australia canberra oceania
fiji suva oceania
"""
ELEMENTS="""
hydrogen H helium He lithium Li beryllium Be boron B carbon C nitrogen N oxygen O fluorine F neon Ne
sodium Na magnesium Mg aluminium Al silicon Si phosphorus P sulfur S chlorine Cl argon Ar potassium K calcium Ca
scandium Sc titanium Ti vanadium V chromium Cr manganese Mn iron Fe cobalt Co nickel Ni copper Cu zinc Zn
gallium Ga germanium Ge arsenic As selenium Se bromine Br krypton Kr rubidium Rb strontium Sr yttrium Y zirconium Zr
niobium Nb molybdenum Mo technetium Tc ruthenium Ru rhodium Rh palladium Pd silver Ag cadmium Cd indium In tin Sn
antimony Sb tellurium Te iodine I xenon Xe caesium Cs barium Ba lanthanum La cerium Ce praseodymium Pr neodymium Nd
promethium Pm samarium Sm europium Eu gadolinium Gd terbium Tb dysprosium Dy holmium Ho erbium Er thulium Tm ytterbium Yb
lutetium Lu hafnium Hf tantalum Ta tungsten W rhenium Re osmium Os iridium Ir platinum Pt gold Au mercury Hg
thallium Tl lead Pb bismuth Bi polonium Po astatine At radon Rn francium Fr radium Ra actinium Ac thorium Th
protactinium Pa uranium U neptunium Np plutonium Pu americium Am curium Cm berkelium Bk californium Cf einsteinium Es fermium Fm
mendelevium Md nobelium No lawrencium Lr rutherfordium Rf dubnium Db seaborgium Sg bohrium Bh hassium Hs meitnerium Mt darmstadtium Ds
roentgenium Rg copernicium Cn nihonium Nh flerovium Fl moscovium Mc livermorium Lv tennessine Ts oganesson Og
"""
def relations():
    countries=[s.split() for s in COUNTRIES.strip().splitlines() if s.strip()]
    elements=ELEMENTS.lower().split()
    assert len(elements)==236
    # The two Americas require two words. Leave this relation unspecified there.
    return {'capital':[(a,b) for a,b,_ in countries if a!='england'],
            'continent':[(a,d) for a,b,d in countries if d!='america'],
            'symbol':list(zip(elements[::2],elements[1::2]))+[('aluminum','al'),('cesium','cs')],
            'atomic':[(a,str(i+1)) for i,a in enumerate(elements[::2])],
            'planet':[(str(i+1),p) for i,p in enumerate('mercury venus earth mars jupiter saturn uranus neptune'.split())]}


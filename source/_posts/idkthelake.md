---
title: "idktheCTF 2026 - idkthelake (OSINT)"
ctf: "idktheCTF 2026"
date: 2026-12-28
categories: osint
tags: [ctf, osint]
difficulty: medium
points: 500
flag_format: "idk{name_of_lake}"
author: "s1imlix (mushroom_soup)"
---

> Boy you thought Ocean Source Intelligence was easy?! Fine, allow me to switch it up. Can you can find this lake?

## Solution

We are given a single {% asset_link idkthelake.png drone photo %} of a lake, with the letters "idk" cut out and the edges torn off. Our goal is to find the name of the lake.

### Some sanity checks

First of all, we want to make sure the file itself is not hiding anything, since that would be way easier than searching the whole world. Running `exiftool` we can see there is no GPS, camera model or comment at all:

```
$ exiftool idkthelake.png
...
File Type                       : PNG
File Type Extension             : png
MIME Type                       : image/png
Image Width                     : 731
Image Height                    : 535
Bit Depth                       : 8
Color Type                      : RGB with Alpha
Compression                     : Deflate/Inflate
Filter                          : Adaptive
Interlace                       : Noninterlaced
SRGB Rendering                  : Perceptual
Gamma                           : 2.2
Pixels Per Unit X               : 3779
Pixels Per Unit Y               : 3779
Pixel Units                     : meters
Image Size                      : 731x535
Megapixels                      : 0.391
```

`binwalk` also finds nothing other than the image itself:

```
$ binwalk idkthelake.png
DECIMAL       HEXADECIMAL     DESCRIPTION
--------------------------------------------------------------------------------
0             0x0             PNG image, 731 x 535, 8-bit/color RGBA, non-interlaced
91            0x5B            Zlib compressed data, compressed
```

Removing the transparency does not help either, as the cut out letters and torn edges are just black underneath.

Thus, the only thing we have is the picture itself. There might be more ways to hide data, but this is not a forensics challenge, so we decided not to look further.

### Reading the photo

At first the photo seems to be taken from straight above, with some reeds at the top left. However, we were wondering why the bottom of the lake is kind of bright. Turns out if we rotate it by 180 degrees, everything makes much more sense:

{% asset_img turned.jpg The photo as given, and rotated by 180 degrees %}

The trees are upright now, and the reeds are right in front of us. The water also gets paler further away, which explains the bright part. So this is just a normal drone photo tilted by about 45 degrees, but given to us upside down!!!

Unfortunately, we only realized this 15 hours after we first opened the challenge (not 15 hours of actual work, that would be crazy), when we went back to look at the photo again. This means every search we did before was using the wrong view, so we had to start over. The correct lake was actually in those results already, but we never noticed it :(

Now we can list what we are looking for:

- Turquoise water, with 140-180 m between the two banks
- A reed bed with a rounded tip at the lower right, followed by a narrow channel and another thin strip of reeds
- A thin pale shore on the right bank, with a steep, dense forest right behind it
- A pale shore on the left bank, with some scattered trees and a white gravel road with some cars, not far from the water

For the width, we took one of the parked cars on the left bank (circled in red, zoomed in at the top left), and pasted it over the lake until we reached the other side for a rough estimation (dumb idea, I know)

{% asset_img cars.jpg The parked car pasted 35 times from one bank to the other %}

It takes around 35 cars. A car is 4-5 m long, so the lake should be 140-180 m wide here. The car is only 11 px long in the photo, so this is just a rough number, but it is enough for searching.

### Finding the lake

The first thing we tried was Yandex reverse image search, which only gave us some generic lake sceneries.

{% asset_img yandex.jpg Yandex image results, with a facepalming frog on top %}

One of us two then thought of this video: [Bad Apple!! but every frame is a real place on Earth (Satellite Imagery)](https://www.youtube.com/watch?v=nw02Enk8o1I). It matches every frame of Bad Apple to a real place using a land/water map of the whole world, so why not do the same with our lake? The map used in the video has a resolution of 10 m, which is too coarse for us since our photo only covers a few hundred meters. Thus, we use the lake outlines from OpenStreetMap as our map instead.

Our first attempt was to match the shoreline in the photo directly with these outlines. We traced the two shores in the photo, then slid them along the outline of each named lake, trying different sizes and rotations. Every position gets a score, based on how far our shores are from the outline and whether the water in the photo lands on water. The positions with the best scores are our candidates, which we then compared with the photo using satellite images from Esri World Imagery.

Here is what the sliding looks like on Beyea Pond in Pennsylvania, moving 22 m at a time. The red and orange lines are our two shores, and the white line is the outline from OpenStreetMap:

{% asset_img sliding.gif Our photo sliding along the outline of Beyea Pond until both shores fit %}

The last position is only around 4 m off, so it became a candidate, although it is clearly not our lake.

However, at some point we noticed that some of our candidates don't even match at first glance. The photo clearly has three separate pieces of land with water between them (the two banks and the reeds), while those candidates do not. It turns out we were trusting the matching score too much, so we made this a hard rule: on the satellite image, the two banks and the reeds have to be on three pieces of land that do not touch each other, otherwise the candidate is thrown out no matter how good its score is.

Even with this rule, and after matching against the satellite images directly as well, we still got fooled by a pond at Zhelin Reservoir in China (29.2474, 115.2837). Its outline fits really well, and when we put our photo on top of the satellite image, even the white line on the shore was there. Then we realized that we were looking at the white line from our own photo...

{% asset_img pond.jpg The photo, the photo on top of the satellite image, and the satellite image alone, with the white line circled %}

In the satellite image alone (on the right), there is no white line along the water, only a straight road further up on the land. What we thought were the reeds at the top left is also just an orchard.

After starting over, we also skipped the lakes around the Mediterranean at first because their files were in another folder, and of course the correct one was among them. We only noticed this on the last night. The outline search did not help either, even after rotating the photo. We only used the two banks, which are just smooth lines, so they fit somewhere on thousands of lakes. Even on the correct lake, the best fit was around 540 m away from where the drone really was. Adding the reeds would not have helped, since OpenStreetMap counts them as part of the lake:

{% asset_img reeds_outline.jpg The OpenStreetMap outline going around the reeds, and our photo at the real spot %}

So the outline alone is not enough, we have to look for the reeds, the forest and the road on the satellite image. Since this was a dead end, we leave out the code for it.

We got to the lake the slow way first, but there is a much shorter way that does not need any outlines, so we show that one here.

What is around the lake is also on OpenStreetMap, and [QLever](https://qlever.dev/osm-planet) lets us query the whole planet at once, so we do not even have to guess the country. We can just describe the lake, and keep adding conditions until the list is short enough to scroll through. The script for counting how many lakes are left after each step is at {% asset_link count_lakes.py %}.

First, the flag is the name of the lake, so it must have a name. It should also be something we can look up, so we ask for a Wikipedia page as well:

```sparql
?lake osmkey:natural "water" ; osmkey:name ?name ; osmkey:wikipedia ?wiki .
```

This gives us 28,086 lakes, which is way too many. Next is the size. The car gave us a width of around 160 m, and with the drone tilted by about 45 degrees, we can see roughly 300 m of the lake:

{% asset_img grid.jpg Our photo with a 50 m grid on the water, 160 m across and 300 m back %}

That is already around 5 ha, so the whole lake should not be smaller than that. We do not know how far it goes on outside of the photo, so we set the upper limit to 100 ha:

```sparql
?lake osm2rdf:area ?area .
FILTER(?area >= 50000 && ?area <= 1000000)
```

Now there are 10,724 left. We also know from the car that the lake is 140-180 m wide. OpenStreetMap does not have the width, but it does have the area and the length of the shoreline. For a long lake, each of the two long sides is about half of the shoreline, so the average width is roughly the area divided by half of the shoreline. The query works this out for every lake by itself. For example, our lake has a shoreline of 1,780 m, so 890 m per side (we only looked these numbers up after finding it):

{% asset_img width.jpg Our lake with its two long sides, its area and the average width %}

The 140-180 m from the car is only the width at one spot, and the rest of the lake can be narrower or wider, so we just hope that the average is somewhere near it. It usually comes out a bit lower: every bend makes the shoreline longer, and since we divide by the shoreline, the result gets smaller. Thus, we leave more room at the bottom and allow 100-200 m:

```sparql
?lake osm2rdf:length ?length .
BIND(2 * ?area / ?length AS ?width)
FILTER(?width >= 100 && ?width <= 200)
```

This leaves us with 3,454. Around 4,200 of the ones that are gone have no shoreline length on QLever at all, so they drop out here too. Then we can use the things around the lake. There are some cars on the left bank, so people can drive there, and lakes like that often have a parking lot somewhere near the shore:

```sparql
?lake geo:hasGeometry/geo:asWKT ?g .
?parking osmkey:amenity "parking" ; geo:hasGeometry/geo:asWKT ?p .
FILTER(geof:metricDistance(?g, ?p) <= 300)
```

1,123 left. Lastly, the forest. On the right bank, the trees start right behind a thin pale shore, which is only about as wide as our car is long, so 4-5 m. The outlines on the map are drawn by hand, so we give it twice that, and look for a forest within 10 m of the lake. OpenStreetMap has two different tags for forests, so we have to check both:

```sparql
{ ?forest osmkey:natural "wood" } UNION { ?forest osmkey:landuse "forest" }
?forest geo:hasGeometry/geo:asWKT ?f .
FILTER(geof:metricDistance(?g, ?f) <= 10)
```

And we are down to 842 lakes. Note that every condition here is also a guess: the idea is to first cut the list down to something we can manage, and if our lake is not in there, we loosen some of the conditions and try again. We got a bit lucky with the parking lot too: the cars in the photo are just on the gravel road, and the parking lot on the map is around 600 m away at the other end of the lake. We also tried to add the gravel road (within 60 m of the lake), but then the query times out. Searching for the road separately and only keeping the lakes that are on both lists leaves 684, and ours is still one of them.

With all of them together, the query is as follows, which can be pasted into QLever directly. It took us about 40 seconds, but it can time out when the server is busy. There is also a script for it at {% asset_link find_lakes.py %} (both scripts only need `requests`):

```sparql
PREFIX osmkey: <https://www.openstreetmap.org/wiki/Key:>
PREFIX osm2rdf: <https://osm2rdf.cs.uni-freiburg.de/rdf#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
PREFIX geof: <http://www.opengis.net/def/function/geosparql/>
SELECT DISTINCT ?lake ?name ?length (geof:centroid(?g) AS ?center) WHERE {
  { SELECT DISTINCT ?lake ?name ?length ?g WHERE {
    ?lake osmkey:natural "water" ; osmkey:name ?name ; osmkey:wikipedia ?wiki ;
          osm2rdf:area ?area ; osm2rdf:length ?length ; geo:hasGeometry/geo:asWKT ?g .
    FILTER(?area >= 50000 && ?area <= 1000000)
    BIND(2 * ?area / ?length AS ?width)
    FILTER(?width >= 100 && ?width <= 200)
    ?parking osmkey:amenity "parking" ; geo:hasGeometry/geo:asWKT ?p .
    FILTER(geof:metricDistance(?g, ?p) <= 300)
  } }
  { ?forest osmkey:natural "wood" } UNION { ?forest osmkey:landuse "forest" }
  ?forest geo:hasGeometry/geo:asWKT ?f .
  FILTER(geof:metricDistance(?g, ?f) <= 10)
}
```

842 is still a lot, but we can scroll through that. The script also puts the satellite images (from Esri) of all of them on one page ({% asset_link lakes.html %}), so we can just scroll through it and open anything that looks similar in Google Maps. Our lake is number 41, marked in red:

{% asset_img lakes_page.jpg Part of the page, the lake is number 41 %}

From the small image alone we cannot really tell, it only looks worth zooming in: a long turquoise lake with dense forest on one side and something brownish at the left end. Clicking on it opens Google Maps at [40.80388, 36.15362](https://www.google.com/maps/@40.80388,36.15362,17z/data=!3m1!1e3). After zooming in on the left end and rotating it so that east is up, that brownish part is actually the reeds, and everything else is in the right place too:

{% asset_img clues.jpg The lake on the page, zoomed in, and the photo, with matching parts numbered %}

### Verifying the match

There is no submission limit, so we could just submit it now. But to be sure that this is not just another lookalike, we tilted the satellite image to the drone's view, so that the two shores and the reeds line up with our photo. This is what the tilting looks like, where the red, orange and yellow lines are the shores and the reeds from our photo, and the grid is 50 m:

{% asset_img tilting.gif The satellite image tilting until its shores land on the lines from our photo %}

Drag the slider to compare the two:

<iframe src="{% asset_path overlap.html %}" title="Our photo and the satellite image with a slider" style="width:100%;height:700px;border:0" loading="lazy" onload="var f=this;function fit(){f.style.height=f.contentDocument.body.scrollHeight+'px'}fit();f.contentWindow.addEventListener('resize',fit)"></iframe>

If the slider does not load, there is also {% asset_link overlap.jpg a picture of it %}.

The only thing we could not explain is that the trees on the left bank look denser on the satellite image. Other than that, the shores, the reeds and the forest are all where they should be.

Thus, the lake is Lake Boraboy in Amasya, Turkey (40.8039, 36.1536) while other sources also call it names like Boraboy Gölü, Borabay Gölü. Both Google Maps in English and [Wikipedia](https://en.wikipedia.org/wiki/Lake_Boraboy) call it "Lake Boraboy", and the flag of the author's previous ocean challenge also used the full name in lowercase with underscores, so we go with this one.

From opening the challenge to finding the lake, it was around 25 hours with many wrong turns. So next time, we should figure out which way is up before searching the whole world.

## Flag

```
idk{lake_boraboy}
```

Satellite images: Esri World Imagery. Map data: © OpenStreetMap contributors.

## Side note

My favorite category is OSINT because it gives me excuses to stare at Google Maps and doze off for a few hours. Thanks for reading all the way to the end!

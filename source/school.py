"""An inexpensive physical fish silhouette for a thousandfold bait ball.
Separate bodies, ventral and dorsal fins, gill shield and deeply forked tail.
The illustrated guide retains the full near-field models."""
from sculpt import *
def build(name,fat):
    m=Form()
    # The centreline, including a narrow caudal peduncle, runs from -X to +X.
    x=A([-.359,-.302,-.213,-.124,.036,.171,.269,.344,.403,.456,.501])
    r=A([.015,.016,.028,.044,.066,.079,.075,.062,.048,.031,.002])*fat
    y=A([.0,-.001,-.002,-.003,-.005,-.004,-.002,.0,.003,.004,.004])
    a=np.linspace(0,TAU,10)[None,:];z=np.sin(a)*r[:,None]*.54
    v=np.stack([x[:,None]+z*.0,np.cos(a)*r[:,None]+y[:,None],z],axis=-1)
    def mark(idx):return A([idx/16.,.0,.5,.4])
    m.surface(v,mark(0),False,close=True)
    def fin(points,idx):
        m.add(A(points),[[0,i,i+1] for i in range(1,len(points)-1)],mark(idx))
    for s in [1,-1]:
        fin([[-.315,0.,0.],[-.354,.024*s,0.],[-.498,.105*s,0.],[-.471,.046*s,0.],[-.408,0.,0.]],1)
        fin([[.204,-.019,s*.041],[.153,-.046,.042*s],[.036,-.058,.072*s],[.171,-.003,.045*s]],3)
        fin([[-.088,-.046,s*.009],[-.127,-.078,s*.021],[-.017,-.055,s*.013]],3)
    fin([[.072,.045,0.],[.062,.111,0.],[-.03,.088,0.],[-.109,.068,0.],[-.113,.037,0.]],1)
    fin([[-.251,-.018,0.],[-.285,-.042,0.],[-.121,-.065,0.],[-.089,-.037,0.]],3)
    m.finish("shoal_"+name,False)
if __name__=="__main__":
    for key,h in [('maiwashi',1.13),('katakuchi',.81),('nishin',1.25),('urumeiwashi',.981)]:build(key,h)

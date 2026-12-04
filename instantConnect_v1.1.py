##--------------------------------------------------------------------------
## ScriptName : instConnect
## Contents   : draw edge between two points or two edges
## Author     : Joe Wu
## URL        : http://im3djoe.com
## Since      : 2024/09
## Version    : 1.0  First version for public test
## Version    : 1.1  multi points connection, fix bug fail when mesh traslate is not 0,0,0
## Install    : copy and paste entire code to a pyhotn script editor run it.
##              drag entire code to shelf to make a button.
##--------------------------------------------------------------------------

import maya.api.OpenMaya as om2
import maya.cmds as mc
import maya.mel as mel

def get_face_normal(face):
    sel_list = om2.MSelectionList()
    sel_list.add(face)
    dag_path, component = sel_list.getComponent(0)
    mfn_mesh = om2.MFnMesh(dag_path)
    it_poly = om2.MItMeshPolygon(dag_path, component)
    face_normal = it_poly.getNormal(om2.MSpace.kWorld)
    return face_normal

def find_most_similar_faces(faceX, faceY):
    max_dot_product = -1
    most_similar_faces = (None, None)
    for fx in faceX:
        normal_x = get_face_normal(fx)
        for fy in faceY:
            normal_y = get_face_normal(fy)
            dot_product = normal_x * normal_y 
            if dot_product > max_dot_product:
                max_dot_product = dot_product
                most_similar_faces = (fx, fy)
    
    return most_similar_faces


def instConnectEdge():   
    selX = mc.ls(sl=1,fl=1) 
    meshName = sel[0].split('.')[0]
    shape_nodes = mc.listRelatives(meshName, shapes=True,f=1)[0]
    edgeANo = selX[0].split('[')[-1].split(']')[0]
    edgeBNo = selX[1].split('[')[-1].split(']')[0]
    if edgeBNo > edgeANo:
        mc.polySplit(shape_nodes, ch=True, s=1, sma=0, ief=0, ep=[(int(edgeBNo), 0.5), (int(edgeANo),0.5 )])
    else:
        mc.polySplit(shape_nodes, ch=True, s=1, sma=0, ief=0, ep=[(int(edgeANo), 0.5), (int(edgeBNo),0.5 )])
    
def instConnectPoint(): 
    selX = mc.ls(sl=1,fl=1) 
    meshName = selX[0].split('.')[0]
    shape_nodes = mc.listRelatives(meshName, shapes=True,f=1)[0]
    edgeGList = []
    faceX = mc.ls(mc.polyListComponentConversion(selX[0], tf=True), fl=True)
    faceY = mc.ls(mc.polyListComponentConversion(selX[1], tf=True), fl=True)
    most_similar = find_most_similar_faces(faceX, faceY)
    for s in selX:
        faceA = mc.ls(mc.polyListComponentConversion(s, tf=True), fl=True)
        getGoodFace = [item for item in faceA if item in most_similar]
        faceEdges = mc.ls(mc.polyListComponentConversion(getGoodFace, te=True), fl=True)
        pointEdges = mc.ls(mc.polyListComponentConversion(s, te=True), fl=True)
        goodEdge = [item for item in faceEdges if item in pointEdges]
        mc.polySelectConstraint(mode=2, type=0x8000, angle=30)
        getEA = mc.ls(selection=True, flatten=True)
        mc.polySelectConstraint(disable=True)
        if getEA:
            edgeGList.append(getEA[0])
        else:
            edgeGList.append(goodEdge[0])
    edgeANo = edgeGList[0].split('[')[-1].split(']')[0]
    edgeBNo = edgeGList[1].split('[')[-1].split(']')[0]
    pointA = selX[0].split('[')[-1].split(']')[0]
    verticesOrderA = mc.polyInfo(edgeGList[0], edgeToVertex=True)[0].split()[2:4]
    edgeAdirection = 0
    if pointA == verticesOrderA[1]:
        edgeAdirection = 1
    
    pointB = selX[1].split('[')[-1].split(']')[0]
    verticesOrderB = mc.polyInfo(edgeGList[1], edgeToVertex=True)[0].split()[2:4]
    edgeBdirection = 0
    if pointB == verticesOrderB[1]:
        edgeBdirection = 1
    if edgeBNo > edgeANo:
        mc.polySplit(shape_nodes, ch=True, s=1, sma=0, ief=0, ep=[(int(edgeBNo), edgeBdirection), (int(edgeANo),edgeAdirection )])
    else:
        mc.polySplit(shape_nodes, ch=True, s=1, sma=0, ief=0, ep=[(int(edgeANo), edgeAdirection), (int(edgeBNo),edgeBdirection )])

def instConnect(): 
    cleanList = ("recordPivotData", "tempIDStore")  
    for c in cleanList:
        if mc.objExists(c):
            mc.delete(c)    
    sel = mc.ls(fl=1,os=1)
    meshName = sel[0].split('.')[0]
    if sel:
        forPoints = mc.filterExpand(sm=31, expand=1)
        forEdges = mc.filterExpand(sm=32, expand=1)
        if forPoints or forEdges:
            mc.group(em=True, name='recordPivotData')
            mc.parent('recordPivotData', meshName)
            mc.setAttr("recordPivotData.translate",0,0,0)
            mc.setAttr("recordPivotData.rotate",0,0,0)
            mc.setAttr("recordPivotData.scale",1,1,1)
            mc.parent('recordPivotData',w=1)
            mc.makeIdentity(meshName, apply=1, t=1, r=1,s=1)
            if forEdges:
                if len(forEdges) == 2:
                    mc.select(sel)   
                    instConnectEdge()
                else:
                    print('select only two edges!!!')
            elif forPoints:
                if len(forPoints) > 2:
                    if mc.objExists('tempIDStore*') == 0:
                        mc.sets(meshName + ".vtx[*]", name= "tempIDStore")
                if len(forPoints) > 1: 
                    for p in range(len(sel)-1):
                        mc.select(sel[p],sel[p+1])
                        instConnectPoint()
            mc.parent(meshName, 'recordPivotData')
            mc.makeIdentity(meshName, apply=1, t=1, r=1,s=1)
            mc.parent(meshName,w=1)
            for c in cleanList:
                if mc.objExists(c):
                    mc.delete(c)
            mc.select(sel) 
            mc.BakeNonDefHistory()
            cmd = ''
            if forEdges:
                cmd  = 'doMenuComponentSelectionExt("' + meshName + '", "edge", 0);'  
            elif forPoints:
                cmd  = 'doMenuComponentSelectionExt("' + meshName + '", "vertex", 0);' 
            mel.eval(cmd)
instConnect()
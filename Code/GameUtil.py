import utime#micropython的延时模块
import FileUtil as fu
import random
import math
from BNADKeyboard import keyCode
from math import ceil
#ceil()返回更大的整数
from BNST7735Driver import BNColor

#======================================================
#预处理自由物体
#将自由物体以中心点归到格子列表中
def preProcessFreeObj(rows,cols,span,foList,pics):
    result=[]
    for i in range(rows):#i行,rows表示有多少行
        currRow=[]#第i行的列表
        for j in range(cols):#j列
            currGrid=[]#依次创建第i行j列的元素
            currRow.append(currGrid)
        result.append(currRow)      
    #result[i,j,k,l...]，每一个i元素代表一个列表(地图每一行)currRow[a,b,...]，每一个a元素代表列表(此行的列元素)currGrid[i] 
    for fo in foList:
       #当前自由物体四个顶点对应的行列集合
       print(type(fo))
       print('123')
       RCSet=set()       
       currBlockX=fo.x
       currBlockY=fo.y
       foW=pics[fo.picId].w
       foH=pics[fo.picId].h
       #下中间点
       currRow=int((currBlockY+foH*3/4)/span)
       currcol=int((currBlockX+foW/2)/span)
       result[currRow][currcol].append(fo)
    return result
#======================================================

#======================================================
#精灵类
class Sprite(object):
    def __init__(self,picIndexList,delay,x,y,isShow):     
        #精灵中用到的图像序号列表
        self.picIndexList=picIndexList
        
        #精灵当前的位置
        self.x=x
        self.y=y
        
        #精灵当前的图像内部索引(从0开始计)
        self.pindex=0#代表的就是picIndexList列表中的第一位数
        
        #精灵每个动作之间的时间差
        self.delay=delay
        #精灵当前动作的起始时间
        self.currStartTime=0
        #当前精灵是否显示
        self.isShow=isShow
    
    #精灵执行动作的方法
    def doAction(self,kc):
        #这里留给子类去具体实现
        print("doAction father")
    
    #绘制精灵的方法
    def drawSelf(self,bnsd,pics,mapStartX,mapStartY):        
        if self.isShow:
            print(mapStartX)#地图:几×几
            print(mapStartY)
            currX=int(mapStartX+self.x)
            currY=int(mapStartY+self.y)
            bnsd.drawPic(currX,currY,sprite_pics[self.picIndexList[self.pindex]])    
#======================================================
#敌人类
class Enemy(object):
    def __init__(self,enemy_pic):
        self.attack=1#所有怪物的基础攻击力
        self.defense=1#所有怪物的基础防御力
   
#英雄类
class Hero(object):
    #hpics包含12幅图
    #依次为向上左0中1右2 向右左3中4右5
    #向下左6中7右8 向左左9中10右11
    #方向 0-向上 1-向右 2-向下 3-向左
    def __init__(self,pics,indexs,x,y,direction,skill_pics):  #这里pics被传zhujue_pics      
        self.indexs=indexs;#用到的图像序号列表
        self.w=pics[indexs[0]].w#这里的pics是和形参pics相关联
        self.h=pics[indexs[0]].h
        self.x=x
        self.y=y
        self.currIndex=1
        self.currDirection=direction
        self.currStartTime=utime.ticks_ms()
        self.delay=300
#==================================     
        self.visible=True
        self.isOpenBag=False
        #上面这两个暂时没有什么用
        self.skill_pics=skill_pics#角色所有技能图标
        
        self.skill_location1=[]
        
        self.skill_location2=[]
        
        #背包各种物品持有数量
        #[血瓶，蓝瓶，经验药水，全能药水，永久攻击力，永久防御力]
        self.potion=[0,0,0,0,0,0]
                
        self.hp=40
        self.mp=40
        self.totalHp=40
        self.totalMp=40
        self.experience=0#经验
        self.level=1#等级
        self.attack=2#默认攻击力        
        self.defense=2#默认防御力
        self.money=0#货币量
        
        self.getSkill=[True,True,True,True,True,True,True,True,
                       True,True,True,True]#当前解锁技能：未开发
        
        self.currentSkill=[False,False,False,False,False,False,False,False,
                       False,False,False,False]#当前战斗可选技能
        for i in range(4):
            if self.getSkill[i]:
                self.skill_location1.append(skill_pics[i])
        for i in range(4,12):
            if self.getSkill[i]:
                self.skill_location2.append(skill_pics[i])
    def Uplevel(self):
        if self.level>=40:
            self.level=40
        if self.experience>=40:
            self.level=self.level+int(self.experience/40)
            self.experience=self.experience%40
            self.attack=2+(self.level-1)*2
            self.defense=2+(self.level-1)*1
            self.totalHp=40+(self.level-1)*5
            self.totalMp=40+(self.level-1)*3
            self.hp=self.totalHp
            self.mp=self.totalMp
            print("英雄升级，当前等级为："+str(self.level))
            
    #获取当前图像绝对索引
    def getPicIndex(self):
        return int(self.indexs[self.currDirection*3+self.currIndex]);    
    #改变方向的方法
    def processKey(self,kc):
        #若没有有效键按下，则显示当前方向站立
        if kc==-1:
            self.currIndex=1#currIndex只取0,1,2吧，1是并脚
            #[代表图集中索引为1的图，不是序号列表的1号元素]->(错误)，
            return
        if (not self.currIndex==1) and (not kc==4):#猜想：不处于对话 和 已经点击任何移动按钮            
            #获取当前时间
            tempTime=utime.ticks_ms()
            #若当前动作播放时间没有到
            if tempTime-self.currStartTime<self.delay:
                return
            else:
               self.currStartTime=utime.ticks_ms()
        
        #根据按键情况计算出新的方向
        tempDirection=-1
        if(kc==0):
           tempDirection=3
        elif (kc==1):
           tempDirection=0
        elif (kc==2):
           tempDirection=2
        elif (kc==3):
           tempDirection=1
        #若新的方向等于原来的方向开始交替左右脚走
        if tempDirection==self.currDirection:
            if self.currIndex==0:
                self.currIndex=2
            else:
                self.currIndex=0
        #否则换方向
        elif (tempDirection!=-1):
           self.currDirection=tempDirection
            
#======================================================

#======================================================
class Scene(object):
    def __init__(self,sceneStack,heroPositionStack,screenWidth,screenHeight,hero,
                 spriteList,mapFname,KTGFname,SJHFname,freeFname,fontfname,pics,zhujue_pics):
        self.zhujue_pics=zhujue_pics
        
        #保存场景栈---->只是一个容器，方便每一个对象使用
        self.sceneStack=sceneStack
        #保存英雄位置栈
        self.heroPositionStack=heroPositionStack
        #加载地图基层
        self.mapData,self.span=fu.loadMap(mapFname)
        #加载可通过信息
        self.mapKTG,_=fu.loadMap(KTGFname)
        #加载事件号信息
        self.mapSJH,_=fu.loadMap(SJHFname)
        
        #屏幕对应地图格子的行列数
        self.screenRows=ceil(screenHeight/self.span)
        self.screenCols=ceil(screenWidth/self.span)
        
        #字库文件名称
        self.fontfname=fontfname
        
        #加载自由物体信息
        self.foList=fu.loadFreeObject(freeFname)
        
        print(len(self.mapData))
        print(len(self.mapData[0]))
        
        self.foList=preProcessFreeObj(len(self.mapData),len(self.mapData[0]),self.span,self.foList,pics)             
        #实际地图原点在屏幕上的坐标
        
        
        self.mapStartX=0
        self.mapStartY=0
        
        
        #实际总的地图尺寸
        self.mapWidth=self.span*len(self.mapData[0])
        self.mapHeight=self.span*len(self.mapData)
        #场景对应的英雄
        self.hero=hero
        #场景中的英雄列表
        self.spriteList=spriteList
        #记录屏幕尺寸
        self.screenWidth=screenWidth
        self.screenHeight=screenHeight
        #图集
        self.pics=pics
        #计算绘制用相关参数
        self.calDrawPara()
        #是否对话中标志
        self.isDialog=False
        #对话句子文字编号索引序列
        self.sentenceList=[]
        #当前显示的句子的索引
        self.sIndex=0
        
        #当前文字图像对象列表       
        self.currStr=[]
        
        #文字显示的位置
        self.textStartX=0
        self.textStartY=0
        #文字显示后英雄的位置
        self.afterTextHeroX=0
        self.afterTextHeroY=0
        
        
    def saveMe(self):
        Mylist=[self.hero.x,self.hero.y]
        file=open("存档.txt","w")
        for i in Mylist:
            file.write(str(i))
            file.write("\n")
        file.close()
    def readSave(self):
        file=open("存档.txt","r")
        saveList=[]
        while True:
            a=file.readline().rstrip("\n")
            if(a==''):
                break
            if(a.isdigit()):
                saveList.append(int(a))
            else:
                saveList.append(a)
        file.close()
        self.hero.x=saveList[0] 
        self.hero.y=saveList[1]   
            
            
    #触发对话后进行此轮对话数据设置的方法
    def setDialogInfo(self,sentenceList,textStartX,textStartY,afterTextHeroX,afterTextHeroY,heroDirection,fname):
        self.isDialog=True
        self.sentenceList=sentenceList
        self.sIndex=0
        #初始化此轮对话中第一句话图像
        self.getCurrChars()
        #文字显示的位置
        self.textStartX=textStartX
        self.textStartY=textStartY
        #文字显示后英雄的位置
        self.afterTextHeroX=afterTextHeroX
        self.afterTextHeroY=afterTextHeroY
        #触发对话后英雄应该为当前方向站立姿态
        self.hero.currDirection=heroDirection
        self.hero.currIndex=1

    #释放内存的方法
    def freeMEM(self):
        del self.mapData
        del self.mapKTG
        del self.mapSJH
        del self.foList
        
    #根据当前英雄位置计算绘制范围参数的方法
    def calDrawPara(self):
        #计算出英雄所在的地图格子行列号
        self.heroRow=int(self.hero.y/self.span);
        self.heroCol=int(self.hero.x/self.span); 
        
        #通过临时英雄的位置推算实际地图原点在屏幕上的坐标
        #以英雄在屏幕中央算
        self.mapStartX=-self.hero.x+self.screenWidth/2-self.hero.w/2
        self.mapStartY=-self.hero.y+self.screenHeight/2-self.hero.h/2
        #确保推算出的实际地图原点在屏幕上的坐标在合理范围
        if(self.mapStartX>0):
           self.mapStartX=0
        elif(self.mapStartX+self.mapWidth<self.screenWidth):
           self.mapStartX=self.screenWidth-self.mapWidth
        if(self.mapStartY>0):
           self.mapStartY=0    
        elif(self.mapStartY+self.mapHeight<self.screenHeight):
           self.mapStartY=self.screenHeight-self.mapHeight
        
        #计算出可能绘制的格子行号列号范围
        self.rowMin=self.heroRow-self.screenRows+1
        self.rowMax=self.heroRow+self.screenRows
        self.colMin=self.heroCol-self.screenCols+1
        self.colMax=self.heroCol+self.screenCols-1    
        if(self.rowMin<0):
            self.rowMin=0
        if(self.rowMax>len(self.mapData)-1):
            self.rowMax=len(self.mapData)-1
        if(self.colMin<0):
            self.colMin=0
        if(self.colMax>len(self.mapData[0])-1):
            self.colMax=len(self.mapData[0])-1  #此方法得到参数：          
    
    #获取一段文本图像列表的方法
    def getCurrChars(self):
        self.currStr.clear()
        currcl=self.sentenceList[self.sIndex]
        for cli in currcl:#遍历一句话的字
            charPic=fu.getSpecCharBNBinPic(self.fontfname,cli,BNColor(8,8,8),BNColor(0,0,0))
            self.currStr.append(charPic)
        self.sIndex=self.sIndex+1
    
    #处理按键的方法
    def processKey(self,adcIn):
        #根据按键上下左右情况移动英雄在地图上的位置
        kc=keyCode(adcIn)
        #英雄处理按键(服务于角色动画)
        if(not self.isDialog):
            self.hero.processKey(kc)
        #若没有有效按键则返回
        if(not kc==-1):              
            #根据按键更新英雄在地图上的位置
            if(kc==1 and (not self.isDialog)):
               self.hero.x=self.hero.x-1
            elif (kc==0 and (not self.isDialog)):
               self.hero.y=self.hero.y-1
            elif (kc==2 and (not self.isDialog)):
               self.hero.y=self.hero.y+1
            elif (kc==3 and (not self.isDialog)):
               self.hero.x=self.hero.x+1
            #按下的如果是发射键
            elif (kc==4):
                #如果当前是对话状态
                if(self.isDialog):
                    if self.sIndex>=len(self.sentenceList):
                       self.isDialog=False
                       self.sIndex=0
                       self.currStr.clear()
                       #对话完成后要到指定新位置以免无限重复触发
                       self.hero.x=self.afterTextHeroX
                       self.hero.y=self.afterTextHeroY
                    else:
                       self.getCurrChars()  
               
            #计算英雄所到网格的可通过性
            isKTGLeftDown=self.mapKTG[int((self.hero.y+self.hero.h-1)/self.span)][int(self.hero.x/self.span)]
            isKTGRightDown=self.mapKTG[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
            isKTGLeftUp=self.mapKTG[int((self.hero.y+self.hero.h-self.hero.h/2)/self.span)][int(self.hero.x/self.span)]
            isKTGRightUp=self.mapKTG[int((self.hero.y+self.hero.h-self.hero.h/2)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
            
            if(isKTGLeftDown==0 or isKTGRightDown==0 or isKTGLeftUp==0 or isKTGRightUp==0):
                if(kc==1):
                   self.hero.x=self.hero.x+1
                elif (kc==0):
                   self.hero.y=self.hero.y+1
                elif (kc==2):
                   self.hero.y=self.hero.y-1
                elif (kc==3):
                   self.hero.x=self.hero.x-1          
            #计算绘制用相关参数
            self.calDrawPara()
        #事件触发处理       
        self.eventProcess(kc) 
    
    #事件触发处理方法
    def eventProcess(self,kc):
        #这里留给子类去具体实现
        print("eventProcess father")
    
    #执行绘制的方法
    def drawScene(self,bnsd,textBgPicIndex,adcIn):
        #绘制地面====================
        i=self.rowMin    #calDrawPara方法得到的参数
        while i<=self.rowMax:
            j=self.colMin
            while j<=self.colMax:
                currBlockX=int(self.mapStartX+j*self.span)
                currBlockY=int(self.mapStartY+i*self.span)            
                if not(currBlockX<=-self.span or currBlockX>=self.screenWidth or currBlockY<=-self.span or currBlockY>=self.screenHeight):  
                    bnsd.drawPic(currBlockX,currBlockY,self.pics[self.mapData[int(i)][int(j)]])  
                j=j+1
            i=i+1
        
        #计算英雄所在网格行列号
        heroCol=int((self.hero.x+self.hero.w/2)/self.span)
        heroRow=int((self.hero.y+self.hero.h*3/4)/self.span)
        #自由物体、英雄、精灵绘制列表
        
        tempDrawList=[]
        zhujuelist=[]
        
        #绘制自由物体====================
        i=self.rowMin-1
        if i<0:i=0
        while i<=self.rowMax:
            j=self.colMin-1
            if j<0:j=0
            while j<=self.colMax:                
                currFoList=self.foList[int(i)][int(j)]
                for fo in currFoList:
                   currBlockX=int(self.mapStartX+fo.x)
                   currBlockY=int(self.mapStartY+fo.y)
                   if not(currBlockX<=-self.pics[fo.picId].w or currBlockX>=self.screenWidth or currBlockY<=-self.pics[fo.picId].h or currBlockY>=self.screenHeight):
                       tempDrawList.append((currBlockX,currBlockY,fo.picId))
                if(heroCol==j and heroRow==i):
                    #绘制可以操控的英雄                    
                    zhujuelist.append((int(self.mapStartX+self.hero.x),int(self.mapStartY+self.hero.y),self.hero.getPicIndex()))                    
                    #tempDrawList.append((int(self.mapStartX+self.hero.x),int(self.mapStartY+self.hero.y),self.hero.getPicIndex()))
                    
                #绘制精灵列表中的精灵
                # print(tempDrawList)
                for cp in self.spriteList:
                    sX=int(self.mapStartX+cp.x)
                    sY=int(self.mapStartY+cp.y)
                    sW=self.pics[cp.picIndexList[cp.pindex]].w
                    sH=self.pics[cp.picIndexList[cp.pindex]].h
                    sCol=int((sX+sW/2)/self.span)
                    sRow=int((sY+sH*3/4)/self.span)
                    if(sCol==j and sRow==i):
                         tempDrawList.append((sX,sY,cp.picIndexList[cp.pindex]))
                         #print(tempDrawList)
                j=j+1
            i=i+1
            
        #实际执行绘制======================
        for d in tempDrawList:
            bnsd.drawPic(d[0],d[1],self.pics[d[2]])#绘制自由物体：精灵，自由物品
            
        if self.hero.visible==True:   
            for d in zhujuelist:
                bnsd.drawPic(d[0],d[1],self.zhujue_pics[d[2]])#绘制主角
            
#         bnsd.drawRect(130,0,35,8,200,True)
#         bnsd.drawRect(130,10,35,8,BNColor(193,210,240),True)
        
        
        
#         for cp in self.spriteList:
#                     sX=int(self.mapStartX+cp.x)
#                     sY=int(self.mapStartY+cp.y)
#                     sW=cp.sprite_pics[cp.picIndexList[cp.pindex]].w
#                     sH=cp.sprite_pics[cp.picIndexList[cp.pindex]].h
#                     sCol=int((sX+sW/2)/self.span)
#                     sRow=int((sY+sH*3/4)/self.span)
#                     print('as1')
#                     bnsd.drawPic(sX,sY,cp.sprite_pics[cp.picIndexList[cp.pindex]])
                    
                    
                    
#                     if(sCol==j and sRow==i):
#                         spritelist.append((sX,sY,cp.picIndexList[cp.pindex]))
#                     print('as2')
        #bnsd.drawRect(230,110,30,30,bnsd.BNcolor(86,85,255),True)
#         for cp in spritelist:
#             print('as3')
#             bnsd.drawPic(cp[0],cp[1],cp.sprite_pics[cp.pindex])  cp:fire对象不可下标
            #此部分有待改进
            
                       
        #绘制当前文字=============================
        if(self.isDialog):
            #绘制背景
            bnsd.drawPic(self.textStartX,self.textStartY,self.pics[textBgPicIndex])
            #绘制文字
            for bp in range(len(self.currStr)):      
               bnsd.drawPic(self.textStartX+16*bp,self.textStartY+10,self.currStr[bp])  
#======================================================
class SelectSkillScene(object):
    def __init__(self,sceneStack,screenWidth,screenHeight,hero,selectskill_pics,fontfname):
        self.sceneStack=sceneStack
        self.screenWidth=screenWidth
        self.screenHeight=screenHeight
        self.hero=hero
        self.selectskill_pics=selectskill_pics
        
        self.fontfname=fontfname
        
        self.choicex=11  
        self.choicey=16
        self.check=0
        
        self.isleft=True
        self.isright=False
        
        self.select1=0#当前选中的技能
        self.select2=0
        
        self.isOK=False
        
        self.temp1=160
        self.temp2=80
        self.count=1
    def processKey(self,adcIn):
        kc=keyCode(adcIn)
        if(self.choicex==11):  #判断当前在选择哪个区域的技能
            self.isleft=True
            self.isright=False
        elif self.choicex>=60 and self.choicex<=124:
            self.isright=True
            self.isleft=False
        else:
            self.isright=False
            self.isleft=False
        if(not kc==-1):                              
            if kc==0:#up
                if self.choicey<=16:#防止越上边界(技能和选框都是)
                    return
                elif self.isleft==True and self.isright==False:    
                    self.choicey-=16
                    self.select1-=1 
                elif self.isleft==False and self.isright==True:
                    self.choicey-=16
                    self.select2-=3                    
                utime.sleep(0.25)
                
            elif kc==1:#left
                if self.isleft==True and self.isright==False:#防止越左边界
                    return
                if self.isleft==False and self.isright==True:
                    if self.choicex==60:
                        self.choicex-=49
                        if self.select2==0:
                            self.select1=0
                        elif self.select2==3:
                            self.select1=1
                        elif self.select2==6:
                            self.select1=2
                        elif self.select2==9:
                            self.select1=3
                    else:
                        self.choicex-=32
                        self.select2-=1
                utime.sleep(0.25)
                
            elif kc==2:#down
                if self.choicey>=64:#防止越下边界
                    return
                elif self.isleft==True and self.isright==False:    
                    self.choicey+=16
                    self.select1+= 1 
                elif self.isleft==False and self.isright==True:
                    self.choicey+=16
                    self.select2+=3                   
                utime.sleep(0.25)
                
            elif kc==3:#right
                if self.isleft==True and self.isright==False:
                    self.choicex+=49
                    if self.select1==0:
                        self.select2=0
                    elif self.select1==1:
                        self.select2=3
                    elif self.select1==2:
                        self.select2=6
                    elif self.select1==3:
                        self.select2=9
                if self.isleft==False and self.isright==True:
                    if self.choicex>=124:#防止越右边界
                        return
                    else:
                        self.choicex+=32
                        self.select2+=1
                utime.sleep(0.25)
#===========================
            if kc==4:
                print(self.select1)
                print(self.select2)
                self.isOK=True
                self.count+=1
        self.eventProcess(kc)
        
    def drawScene(self,bnsd,textBgPicIndex,adcIn):
        bnsd.drawPic(0,0,self.selectskill_pics[0]) #背景
        for i in range(4):
            bnsd.drawPic(11,16+i*16,self.hero.skill_location1[i])#当前技能
        for i in range(4,7):
            bnsd.drawPic(60+(i-4)*32,16,self.hero.skill_location2[i-4]) #第一排可选技能
        for i in range(7,10):
            bnsd.drawPic(60+(i-7)*32,32,self.hero.skill_location2[i-4]) #第二排可选技能
        for i in range(10,12):
            bnsd.drawPic(60+(i-10)*32,48,self.hero.skill_location2[i-4]) #第三排可选技能
            
        bnsd.drawRect(self.choicex-1,self.choicey-1,34,18,BNColor(3,155,229),False)  #画浮选框   
        bnsd.drawRect(self.choicex,self.choicey,32,16,BNColor(3,155,229),False)
        if self.isOK==True and self.count%3==2 and self.isleft==True:  #如果左边已经选好
            self.temp1=self.choicex
            self.temp2=self.choicey
            self.isOK=False
        bnsd.drawRect(self.temp1-1,self.temp2-1,34,18,BNColor(255,0,0),False)  #画确定框
        bnsd.drawRect(self.temp1,self.temp2,32,16,BNColor(255,0,0),False)
        
        if self.count%3==0 and self.isOK==True and self.isright==True: #如果右边也选好了
            if self.select2==9 or self.select2==10 or self.select2==8 or self.select2==11:
                return
            else:
                print("我正在换技能")
                temppic=self.hero.skill_location1[self.select1]
                self.hero.skill_location1[self.select1]=self.hero.skill_location2[self.select2]
                self.hero.skill_location2[self.select2]=temppic
                self.isOK=False
                self.count+=1
            
#     def getCurrChars(self):
#         self.currStr.clear()
#         currcl=self.sentenceList[self.sIndex]
#         for cli in currcl:
#             charPic=fu.getSpecCharBNBinPic(self.fontfname,cli,BNColor(8,8,8),BNColor(0,0,0))
#             self.currStr.append(charPic)
#         self.sIndex=self.sIndex+1   
#     def eventProcess(self,kc):
#         print("eventProcess father SelectSkill")        
#     def setDialogInfo(self,sentenceList,textStartX,textStartY,afterTextHeroX,afterTextHeroY,heroDirection,fname):
#         pass
#     
class ZDScene(object):
    def __init__(self,sceneStack,heroPositionStack,screenWidth,screenHeight,hero,zhan_pics,fontfname):
        self.control=True#控制_参数(使按下退出键调整 退出 和 提示框 的顺序)
        self.heroHp=hero.hp#1级默认40
        self.heroMp=hero.mp#1级默认40
        self.heroAttack=hero.attack#默认2,每次战斗恢复当前英雄所拥有的正常攻击力
        self.heroDef=hero.defense#默认为2
        self.cutMagic=1#扣去魔力值
        print("1英雄攻击力：")
        print(self.heroAttack)
        self.count=1#回合缓冲值
        
        self.select=1#当前选中技能
        
        
        self.isBattle=False#是否进入战斗状态
        self.isState=False
        self.round=0#进入战斗当前是主角的回合
        
        #保存场景栈
        self.sceneStack=sceneStack
        #保存英雄位置栈
        self.heroPositionStack=heroPositionStack
        #场景对应的英雄
        self.hero=hero
        #记录屏幕尺寸
        self.screenWidth=screenWidth
        self.screenHeight=screenHeight
        #图集
        self.zhan_pics=zhan_pics
        
        #self.enemyHp=40#敌人默认下限血量
        #self.enemyAttack=5#敌人默认下限攻击
        #self.enemyDef=1#敌人默认下限防御
        #self.enemy=[17,18,19,20,21,22,23]
        self.enemy=[
            [60,60,6,6,2,2,55,50],
            [80,80,8,8,8,8,75,50],
            [150,150,10,10,3,3,165,200],
            [200,200,15,15,10,10,100,250],
            [200,200,20,20,8,8,140,300],
            [40,40,5,5,1,1,35,50],
            [180,180,10,10,5,5,450,200]
                    ]
        #[默认总血量，目前血量，默认攻击力,当前攻击力，默认防御力,当前防御力,掉落经验值,掉落钱]
        #self.enemyAttribute=[]
        #enemy[self.currentEnemy-17]
        
        
        #标志量
        self.mustexit=False
        self.inDraw=False
        self.jianY=16
#================================对话：
        self.isDialog=False#是否对话中标志
        self.currentEnemy=17#当前敌人,14是骷髅怪
        
        self.isExit=0#1表示是，2表示否
        
        #对话句子文字编号索引序列
        self.sentenceList=[]
        #当前显示的句子的索引
        self.sIndex=0
        #当前文字图像对象列表
        self.currStr=[]
        #文字显示的位置
        self.textStartX=0
        self.textStartY=0
        #文字显示后英雄的位置
        self.afterTextHeroX=0
        self.afterTextHeroY=0
        self.fontfname=fontfname
        self.hero.currentSkill[self.hero.skill_pics.index(self.hero.skill_location1[0])]=True   
    def processKey(self,adcIn):
        kc=keyCode(adcIn)
        if(kc==4):
            self.isBattle=True
        if(not self.isBattle):
            self.hero.processKey(kc)
        #若没有有效按键则返回
        if(not kc==-1):              
            #控制选框的位置           
            if kc==0:
                if self.jianY<=16:
                    self.jianY=16
                else:
                    self.jianY=self.jianY-15
                utime.sleep(0.26)
                if self.select<=1 :
                    self.select=1
                else:
                    self.select-=1
            elif kc==2:
                if self.jianY>=61:
                    self.jianY=61
                else:
                    self.jianY=self.jianY+15
                utime.sleep(0.26)
                if self.select>=4:
                    self.select=4
                else:
                    self.select+=1
                    
            if self.select==1 and kc==1:#按下1键且选择了1技能则释放技能          
                self.hero.currentSkill[self.hero.skill_pics.index(self.hero.skill_location1[0])]=True   
            if self.select==2 and kc==1:
                self.hero.currentSkill[self.hero.skill_pics.index(self.hero.skill_location1[1])]=True   
            if self.select==3 and kc==1:
                self.hero.currentSkill[self.hero.skill_pics.index(self.hero.skill_location1[2])]=True      
            if self.select==4 and kc==1:
                self.hero.currentSkill[self.hero.skill_pics.index(self.hero.skill_location1[3])]=True   
                
            if (kc==3) and self.isState:             
                if(self.isState):                  
                    if self.sIndex>=len(self.sentenceList):                      
                        self.sIndex=0
                        self.isState=False
                        self.mustexit=True
                        self.currStr.clear()
                        self.hero.experience+=self.enemy[self.currentEnemy-17][6]#战斗获得经验
                        self.hero.money+=self.enemy[self.currentEnemy-17][7]#战斗获得钱钱
                        self.hero.Uplevel()
                        self.heroHp=self.hero.hp
                        self.heroMp=self.hero.mp
                        print("英雄当前经验值"+str(self.hero.experience))
                        print("英雄当前等级"+str(self.hero.level))
                    else:                    
                        print("继续输出")
                        self.getCurrChars()
                        
            if(kc==4) and self.isDialog:#取消提示
                self.isDialog=False
                self.control=True
                self.currStr.clear()              
#===============================================================================状态判断
                
            if self.hero.currentSkill[0] and kc==1:
                if self.hero.mp<4:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足！
                    
            if self.hero.currentSkill[1] and kc==1:#使用1技能时，判断情况
                if self.hero.mp<2:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足！
                    
            if self.hero.currentSkill[2] and kc==1:#使用2技能时，判断情况
                if self.hero.hp>=self.hero.totalHp:
                    sentenceList=[
                      [19,35,122,119,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#血量已满！
                else:
                    sentenceList=[
                      [19,35,116,39]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#回复血量
                if self.hero.mp<2:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足！
                    
            if self.hero.currentSkill[3] and kc==1:
                if self.hero.mp<3:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足
                    
            if self.hero.currentSkill[4] and kc==1:
                if self.hero.mp<3:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足
                    
            if self.hero.currentSkill[5] and kc==1:
                if self.hero.mp<5:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足！
                    
            if self.hero.currentSkill[6] and kc==1:
                if self.hero.mp<7:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足
                    
            if self.hero.currentSkill[7] and kc==1:
                if self.hero.mp<10:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足！
                    
            if self.hero.currentSkill[8] and kc==1:
                if self.hero.mp<8:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足！
                    
            if self.hero.currentSkill[9] and kc==1:
                if self.hero.mp<5:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足！
                    
            if self.hero.currentSkill[10] and kc==1:
                if self.hero.mp<8:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足！
                    
            if self.hero.currentSkill[11] and kc==1:
                if self.hero.mp<10:
                    sentenceList=[
                      [2,1,65,110,7]
                       ]
                    self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")#魔力不足！
#===============================================================================
        self.eventProcess(kc)#处理在战斗时的事件       
    #执行绘制的方法
    def drawScene(self,bnsd,textBgPicIndex,adcIn):
        kc=keyCode(adcIn)
        isFill=True#血条填充状态
        if self.isBattle:
            if self.currentEnemy==20 or self.currentEnemy==21 or self.currentEnemy==22:
                bnsd.drawPic(0,0,self.zhan_pics[5])#草地上战斗背景图
            else:
                bnsd.drawPic(0,0,self.zhan_pics[4])#山洞里战斗背景图
            
            bnsd.drawPic(36,32,self.zhan_pics[13])#主角图片
            bnsd.drawPic(112,0,self.zhan_pics[self.currentEnemy])#敌人待机图1
            bnsd.drawPic(0,0,self.zhan_pics[1])#技能框图片
            
            bnsd.drawPic(0,13,self.hero.skill_location1[0])#当前技能1
            bnsd.drawPic(0,29,self.hero.skill_location1[1])#当前技能2
            bnsd.drawPic(0,45,self.hero.skill_location1[2])#当前技能3
            bnsd.drawPic(0,61,self.hero.skill_location1[3])#当前技能4
            
            bnsd.drawPic(36,6,self.zhan_pics[2])#主角血条框
            bnsd.drawPic(36,14,self.zhan_pics[3])#主角蓝条框
            
            bnsd.drawRect(50,8,int((self.heroHp/self.hero.totalHp)*40),3,BNColor(255,0,0),isFill)#主角血量条
            bnsd.drawRect(50,16,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)#主角蓝量条
            
            bnsd.drawPic(103,52,self.zhan_pics[2])#敌人血条框
            bnsd.drawRect(117,54,int((self.enemy[self.currentEnemy-17][1]/self.enemy[self.currentEnemy-17][0])*40),
                          3,BNColor(255,0,0),isFill)#敌人血量条
            
            bnsd.drawRect(0,self.jianY-2,30,16,BNColor(255,0,0),False)#选中框
            bnsd.drawRect(1,self.jianY-1,30,16,BNColor(255,0,0),False)#选中框
            
            #BOSS:骷髅敌人的回合，攻击默认为20，血量200，暂未设置防御力
            if self.round==1 and self.currentEnemy==14:
                for i in range(2):   
                    bnsd.drawPic(112-(i+1)*20,0+(i+1)*8,self.zhan_pics[self.currentEnemy+1+i])#敌人特效
                    
                #英雄扣血,enemyAttack*6为30点的攻击，较危险
                self.heroHp=self.heroHp+self.heroDef-self.enemyAttack*6 
                bnsd.drawRect(50,16,1*40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(50,16,int((self.heroHp/self.hero.totalHp)*40),3,BNColor(255,0,0),isFill)
                #恢复下一回合的默认攻击力(基础倍率:6)
                self.enemyAttack=5*6
                self.count+=1
                #换回合
                self.round=0
                
            #其他敌人:小怪
            elif self.round==1:#地图室外1，22号怪，难度：最简单
                #显示不同位置的怪物图片
                bnsd.drawPic(112,0,self.zhan_pics[self.currentEnemy])
                
                self.heroHp=self.heroHp+self.heroDef-self.enemy[self.currentEnemy-17][3]    #英雄扣血self.enemy[self.currentEnemy-17][3]为当前敌人攻击力
                print("敌方正在打我")
                bnsd.drawPic(50,30,self.zhan_pics[8])#统一敌人特效
                
                bnsd.drawRect(50,16,1*40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(50,16,int((self.heroHp/self.hero.totalHp)*40),3,BNColor(255,0,0),isFill)
                self.enemy[self.currentEnemy-17][3]=self.enemy[self.currentEnemy-17][2]#恢复本回合默认攻击力
                #self.enemy[self.currentEnemy-17][5]=self.enemy[self.currentEnemy-17][4]#恢复本回合默认防御力
                self.count+=1
                self.round=0
                
            #绘画英雄的反击技能功能
            self.drawSkillEffect(bnsd) 
#===============================================================================
            #判断对方状态:
            if self.enemy[self.currentEnemy-17][1]<=0 and (not self.isState):
                if self.currentEnemy==17:
                    sentenceList=[
                          [8,10,5,53],
                          [34,33],
                          [56,52,76,42,42],
                          [57,118,76,42,30]
                          ]
                elif self.currentEnemy==18:
                    sentenceList=[
                          [8,10,5,53],
                          [34,33],
                          [56,52,76,81,42],
                          [57,118,76,42,30]
                          ]
                elif self.currentEnemy==19:
                    sentenceList=[
                          [8,10,5,53],
                          [34,33],
                          [56,52,76,15,80,42],
                          [57,118,76,16,30,30]
                          ]
                elif self.currentEnemy==20:
                    sentenceList=[
                          [8,10,5,53],
                          [34,33],
                          [56,52,76,15,30,30],
                          [57,118,76,16,42,30]
                          ]
                elif self.currentEnemy==21:
                    sentenceList=[
                          [8,10,5,53],
                          [34,33],
                          [56,52,76,15,41,30],
                          [57,118,76,17,30,30]
                          ]
                elif self.currentEnemy==22:                 
                    sentenceList=[
                          [8,10,5,53],
                          [34,33],
                          [56,52,76,17,42],
                          [57,118,76,42,30]
                          ]
                elif self.currentEnemy==23:
                    sentenceList=[
                          [8,10,5,53],
                          [34,33],
                          [56,52,76,41,42,30],
                          [57,118,76,16,30,30]
                          ]
                self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")
                self.inDraw=True
                self.isState=True

            #判断我方状态
            elif self.heroHp<=0:
                sentenceList=[
                      [8,10,77,72]
                       ]
                self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")
                self.inDraw=True
            
            if(kc==4) and self.isDialog and self.inDraw:
                #取消提示:注意draw方法里，退出对话都是默认退出战斗的           
                self.isDialog=False
                self.mustexit=True
                self.inDraw=False
                self.currStr.clear()
                
            if self.count%2==0:#偶数轮到主角,(作为缓冲区)
                utime.sleep(0.5)
                self.round=1
                
            if(self.isDialog):
                #绘制背景
                bnsd.drawPic(self.textStartX,self.textStartY,self.zhan_pics[textBgPicIndex])
                #绘制文字
                for bp in range(len(self.currStr)):      
                    bnsd.drawPic(self.textStartX+16*bp,self.textStartY+10,self.currStr[bp])
            if(self.isState):
                #绘制背景
                bnsd.drawPic(self.textStartX,self.textStartY,self.zhan_pics[textBgPicIndex])
                #绘制文字
                for bp in range(len(self.currStr)):      
                    bnsd.drawPic(self.textStartX+16*bp,self.textStartY+10,self.currStr[bp]) 
#         ZDSence.processKey(adcIn)
#         释放内存的方法
#     def freeMEM(self):
#         del self.mapData
#         del self.mapKTG
#         del self.mapSJH
#         del self.foList
    def drawSkillEffect(self,bnsd):#技能效果方法
        isFill=True
        if self.hero.currentSkill[0] and self.round==0 :#------------------------技能0效果：多重电极：不攻击对方，麻痹对方，使对方此次攻击力为原本的70%,并使英雄此次战斗中攻击永久加1，消耗4
            self.hero.currentSkill[0]=False
            if self.heroHp>0 and self.heroMp>4:
                bnsd.drawPic(50,16,self.zhan_pics[10])#-----画特效
                
                self.enemy[self.currentEnemy-17][3]=self.enemy[self.currentEnemy-17][3]*0.7#改变敌人攻击力
                self.hero.mp -= self.cutMagic*4#消耗蓝量4
                self.heroAttack += 1
                
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                
                print("2英雄攻击力：")
                print(self.heroAttack)
            else:
                return
            self.count+=1
            
        elif self.hero.currentSkill[1] and self.round==0 :#------------------------技能1效果：风刃:造成英雄攻击力相当于2倍的攻击，消耗2
            self.hero.currentSkill[1]=False
            if self.heroHp>0 and self.heroMp>2:
                for i in range(2):
                    bnsd.drawPic(70+i*20,16+i*3,self.zhan_pics[7-i])#-----画特效
                    
                    self.enemy[self.currentEnemy-17][1] = self.enemy[self.currentEnemy-17][1]+self.enemy[self.currentEnemy-17][5]-self.heroAttack*2 #敌人扣血-------->敌人血量+敌人防御-我方攻击力*2
                    
                    bnsd.drawRect(117,54,40,3,BNColor(255,255,255),isFill)
                    bnsd.drawRect(117,54,int((self.enemy[self.currentEnemy-17][1]/self.enemy[self.currentEnemy-17][0])*40),
                                  3,BNColor(255,0,0),isFill)
                    
                    self.heroMp -= self.cutMagic*2#消耗蓝量
                    
                    bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)
                    bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                    
                    print("3英雄攻击力：")
                    print(self.heroAttack)
            else:
                return
            self.count+=1
            
        elif self.hero.currentSkill[2] and self.round==0 :#---------------------技能2效果:回血：恢复当前血量的15%，消耗2
            self.hero.currentSkill[2]=False
            if self.heroHp<self.hero.totalHp and self.heroHp>0 and self.heroMp>2:
                
                self.heroHp = self.heroHp+self.hero.totalHp*0.15#技能回血
                
                if self.heroHp >= self.hero.totalHp:#如果回血后超过血量上限就回满
                    self.heroHp=self.hero.totalHp
                    
                bnsd.drawRect(50,16,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(50,16,int((self.heroHp/self.hero.totalHp)*40),3,BNColor(255,0,0),isFill)
                
                self.heroMp -= self.cutMagic*2#消耗蓝量
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
            else:
                return
            self.count+=1
            
        elif self.hero.currentSkill[3] and self.round==0:#-----------------------技能3效果：混乱：使敌人的攻击对自己造成伤害，但伤害衰减为基础的80%，我方也对自己造成相当于攻击为50%的伤害(但不会使自己死亡)，消耗3
            self.hero.currentSkill[3]=False
            if self.heroHp>0 and self.heroMp>3:
                bnsd.drawPic(50,16,self.zhan_pics[11])#-----画特效
                self.enemy[self.currentEnemy-17][1] =self.enemy[self.currentEnemy-17][1]-round(self.enemy[self.currentEnemy-17][3]*0.2)
                bnsd.drawRect(117,54,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(117,54,int((self.enemy[self.currentEnemy-17][1]/self.enemy[self.currentEnemy-17][0])*40),
                              3,BNColor(255,0,0),isFill)
                
                self.heroMp -= self.cutMagic*3#消耗蓝量
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                
                self.heroHp =self.heroHp-round(self.heroAttack/2)
                if self.heroHp<=0:
                    self.heroHp=1
                bnsd.drawRect(50,16,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(50,16,int((self.heroHp/self.hero.totalHp)*40),3,BNColor(255,0,0),isFill)
            else:
                return
            self.count+=1
            
        elif self.hero.currentSkill[4] and self.round==0:#-----------------------技能4效果:流血刃：普通倍率(1倍伤害)几率造成3倍伤害，消耗3
            self.hero.currentSkill[4]=False
            if self.heroHp>0 and self.heroMp>2:
                
                bnsd.drawPic(50,16,self.zhan_pics[12])#-----画特效
                
                self.heroMp -= self.cutMagic*2#消耗蓝量
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)                  
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                if(random.random()<0.25):
                    self.enemy[self.currentEnemy-17][1] -= self.heroAttack*3 #敌人扣血：[1]是敌人当前血量-------->我方攻击力*3
                else: 
                    self.enemy[self.currentEnemy-17][1] -= self.heroAttack #敌人扣血-------->我方攻击力
                bnsd.drawRect(117,54,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(117,54,int((self.enemy[self.currentEnemy-17][1]/self.enemy[self.currentEnemy-17][0])*40),
                              3,BNColor(255,0,0),isFill)
                    
            else:
                return
            self.count+=1
            
        elif self.hero.currentSkill[5] and self.round==0:#-----------------------技能5效果:荼毒：造成150%的伤害，并使对方本回合无法攻击，消耗5
            self.hero.currentSkill[5]=False
            if self.heroHp>0 and self.heroMp>5:
                bnsd.drawPic(50,16,self.zhan_pics[9])#-----画特效
                self.heroMp -= self.cutMagic*5#消耗蓝量
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)                  
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                
                self.enemy[self.currentEnemy-17][1] = self.enemy[self.currentEnemy-17][1]+self.enemy[self.currentEnemy-17][5]-self.heroAttack*1.5 #敌人扣血-------->我方攻击力150%
                
                bnsd.drawRect(117,54,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(117,54,int((self.enemy[self.currentEnemy-17][1]/self.enemy[self.currentEnemy-17][0])*40),
                              3,BNColor(255,0,0),isFill) 
            else:
                return
            self.count+=2#跳回合
            
        elif self.hero.currentSkill[6] and self.round==0:#-----------------------技能6效果:烈阳风暴，永久提升此次战斗3点攻击，消耗7
            self.hero.currentSkill[6]=False
            if self.heroHp>0 and self.heroMp>7:
                
                bnsd.drawPic(50,16,self.zhan_pics[12])#-----画特效
                self.heroMp -= self.cutMagic*7#消耗蓝量
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)                  
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                self.heroAttack=heroAttack+3
            else:
                return
            self.count+=1
        elif self.hero.currentSkill[7] and self.round==0:#-----------------------技能7效果:沐光流：此次战斗减少所有魔力消耗为80%，消耗10魔力，并恢复当前魔力总值的30%
            self.hero.currentSkill[7]=False
            if self.heroHp>0 and self.heroMp>10:
                self.heroMp -= self.cutMagic*10#消耗蓝量
                bnsd.drawPic(50,16,self.zhan_pics[8])#-----画特效
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)                  
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                
                self.heroMp=self.heroMp+self.hero.totalMp*0.3#恢复魔力
                if self.heroMp>=self.hero.totalMp:
                    self.heroMp=self.hero.totalMp
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)                  
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                self.cutMagic=self.cutMagic*0.8             
            else:
                return
            self.count+=1
        elif self.hero.currentSkill[5] and self.round==0:#-----------------------技能8效果:破阵剑刃：对敌方造成140%伤害，同时使对方此次战斗防御永久下降2点，消耗8
            self.hero.currentSkill[5]=False
            if self.heroHp>0 and self.heroMp>8:
                self.heroMp -= self.cutMagic*8#消耗蓝量
                bnsd.drawPic(50,16,self.zhan_pics[10])#-----画特效
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)                  
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                self.enemy[self.currentEnemy-17][5]=self.enemy[self.currentEnemy-17][5]-2
                self.enemy[self.currentEnemy-17][1] = self.enemy[self.currentEnemy-17][1]+self.enemy[self.currentEnemy-17][5]-self.heroAttack*1.4 #敌人扣血-------->我方攻击力150%
                
                bnsd.drawRect(117,54,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(117,54,int((self.enemy[self.currentEnemy-17][1]/self.enemy[self.currentEnemy-17][0])*40),
                              3,BNColor(255,0,0),isFill) 
            else:
                return
            self.count+=1
        elif self.hero.currentSkill[9] and self.round==0:#-----------------------技能9效果:守护：此局永久提高2倍防御力，消耗5
            self.hero.currentSkill[9]=False
            if self.heroHp>0 and self.heroMp>5:
                bnsd.drawPic(50,16,self.zhan_pics[10])#-----画特效
                self.heroMp -= self.cutMagic*5#消耗蓝量
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)                  
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                self.heroDef=self.heroDef*2
            else:
                return
            self.count+=1
        elif self.hero.currentSkill[10] and self.round==0:#-----------------------技能10效果:裂颅，造成10点伤害，对方hp越低伤害越高，每低20点伤害加5，消耗8
            self.hero.currentSkill[10]=False
            if self.heroHp>0 and self.heroMp>8: 
                self.heroMp -= self.cutMagic*8#消耗蓝量
                bnsd.drawPic(50,16,self.zhan_pics[11])#-----画特效
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)                  
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                
                self.enemy[self.currentEnemy-17][1] = self.enemy[self.currentEnemy-17][1]-10-(self.enemy[self.currentEnemy-17][0]-self.enemy[self.currentEnemy-17][1])/20
                bnsd.drawRect(117,54,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(117,54,int((self.enemy[self.currentEnemy-17][1]/self.enemy[self.currentEnemy-17][0])*40),
                              3,BNColor(255,0,0),isFill)
            else:
                return
            self.count+=1
        elif self.hero.currentSkill[11] and self.round==0:#-----------------------技能11效果:痛苦之源：平分敌人和自己的血量，消耗15
            self.hero.currentSkill[11]=False
            if self.heroHp>0 and self.heroMp>15:
                self.heroMp -= self.cutMagic*15
                bnsd.drawPic(50,16,self.zhan_pics[9])#-----画特效
                bnsd.drawRect(50,8,40,3,BNColor(255,255,255),isFill)                  
                bnsd.drawRect(50,8,int((self.heroMp/self.hero.totalMp)*40),3,BNColor(193,210,240),isFill)
                
                tempHp=(self.enemy[self.currentEnemy-17][1]+self.heroHp)/2
                
                if tempHp>=self.hero.totalHp:#防止血量越界
                    tempHp=self.hero.totalHp
                elif tempHp>=self.enemy[self.currentEnemy-17][0]:
                    tempHp=self.enemy[self.currentEnemy-17][0]
                    
                bnsd.drawRect(117,54,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(117,54,int((tempHp/self.enemy[self.currentEnemy-17][0])*40),
                              3,BNColor(255,0,0),isFill)
                bnsd.drawRect(50,16,40,3,BNColor(255,255,255),isFill)
                bnsd.drawRect(50,16,int((tempHp/self.hero.totalHp)*40),3,BNColor(255,0,0),isFill)
            else:
                return
            self.count+=1
    def getCurrChars(self):
        self.currStr.clear()
        currcl=self.sentenceList[self.sIndex]
        for cli in currcl:
            charPic=fu.getSpecCharBNBinPic(self.fontfname,cli,BNColor(8,8,8),BNColor(0,0,0))
            self.currStr.append(charPic)
        self.sIndex=self.sIndex+1   
    #处理按键的方法
    def eventProcess(self,kc):
        print("eventProcess father")        
    def setDialogInfo(self,sentenceList,textStartX,textStartY,afterTextHeroX,afterTextHeroY,heroDirection,fname):
        self.isDialog=True
        self.isState=True
        self.sentenceList=sentenceList
        self.sIndex=0
        #初始化此轮对话中第一句话图像
        self.getCurrChars()
        #文字显示的位置
        self.textStartX=textStartX
        self.textStartY=textStartY
        #文字显示后英雄的位置
        self.afterTextHeroX=afterTextHeroX
        self.afterTextHeroY=afterTextHeroY
        #触发对话后英雄应该为当前方向站立姿态
        self.hero.currDirection=heroDirection
        self.hero.currIndex=1
#======================================================
class BagScene(object):   
    choiceX=120
    choiceY=60
    choiceStep=20
    def __init__(self,sceneStack,heroPositionStack,screenWidth,screenHeight,hero,tiaozhuanzhi,bag_pics,fontfname):
        self.isKQ=False
        self.sceneStack=sceneStack
        self.heroPositionStack=heroPositionStack
        self.hero=hero
        self.screenWidth=screenWidth
        self.screenHeight=screenHeight
        self.bag_pics=bag_pics
        self.hero.visible=True
        self.tiaozhuanzhi=tiaozhuanzhi
        
        #提示对话有关
        self.isDialog=False#是否对话中标志
        self.sentenceList=[]#对话句子文字编号索引序列      
        self.sIndex=0#当前显示的句子的索引       
        self.currStr=[]#当前文字图像对象列表        
        self.textStartX=0#文字显示的位置
        self.textStartY=0      
        self.afterTextHeroX=0#文字显示后英雄的位置
        self.afterTextHeroY=0
        self.fontfname=fontfname
    def processKey(self,adcIn):
        kc=keyCode(adcIn)
        if(kc==5):
            self.isKQ=True
        if(not self.isKQ):
            self.hero.processKey(kc)
        #若没有有效按键则返回
        if(not kc==-1):              
            #控制选框的位置
            #left
            if kc==1:
                if BagScene.choiceX<=20*5:
                    BagScene.choiceX=20*5
                else:
                    BagScene.choiceX=BagScene.choiceX-BagScene.choiceStep
                utime.sleep(0.25)
            #up
            elif kc==0:
                if BagScene.choiceY<=0:
                    BagScene.choiceY=0
                else:
                    BagScene.choiceY=BagScene.choiceY-BagScene.choiceStep
                utime.sleep(0.25)
            #right
            elif kc==3:
                if BagScene.choiceX==20*6:
                    BagScene.choiceX=20*6
                else:
                    BagScene.choiceX=BagScene.choiceX+BagScene.choiceStep
                utime.sleep(0.25)
            #down
            elif kc==2:
                if BagScene.choiceY>=20*3:
                    BagScene.choiceY=20*3
                else:
                    BagScene.choiceY=BagScene.choiceY+BagScene.choiceStep
                utime.sleep(0.25)
            if(kc==5) and self.isDialog:#取消提示
                self.isDialog=False
                self.control=True
                self.currStr.clear()
        self.eventProcess(kc)
    #执行绘制的方法
    def drawScene(self,bnsd,textBgPicIndex,adcIn):
        if self.isKQ:        
            bnsd.drawPic(0,0,self.bag_pics[1])#背景
            bnsd.drawRect(BagScene.choiceX,BagScene.choiceY,20,20,BNColor(0,0,0),False)
            bnsd.drawRect(BagScene.choiceX-1,BagScene.choiceY-1,22,22,BNColor(0,0,0),False)
            bnsd.drawRect(25,27,int(self.hero.hp*38/self.hero.totalHp),6,BNColor(255,0,0),True)
            bnsd.drawRect(25,38,int(self.hero.mp*38/self.hero.totalMp),6,BNColor(0,0,255),True)
            bnsd.drawText(str(self.hero.attack),BNColor(0,0,0),25,48)
            bnsd.drawText(str(self.hero.defense),BNColor(0,0,0),25,59)
            bnsd.drawText(str(self.hero.money),BNColor(0,0,0),25,70)
            bnsd.drawText(str(self.hero.level),BNColor(255,202,40),36,5)
            bnsd.drawRect(29,16,self.hero.experience,6,BNColor(255,202,4),True)
        if(self.isDialog):
                #绘制背景
                bnsd.drawPic(self.textStartX,self.textStartY,self.bag_pics[textBgPicIndex])
                #绘制文字
                for bp in range(len(self.currStr)):      
                    bnsd.drawPic(self.textStartX+16*bp,self.textStartY+10,self.currStr[bp])
        
    def getCurrChars(self):
        self.currStr.clear()
        currcl=self.sentenceList[self.sIndex]
        for cli in currcl:
            charPic=fu.getSpecCharBNBinPic(self.fontfname,cli,BNColor(8,8,8),BNColor(0,0,0))
            self.currStr.append(charPic)
        self.sIndex=self.sIndex+1 
    def eventProcess(self,kc):
        print("背包子类正在实现")     
    def setDialogInfo(self,sentenceList,textStartX,textStartY,afterTextHeroX,afterTextHeroY,heroDirection,fname):
        self.isDialog=True
        self.sentenceList=sentenceList
        self.sIndex=0
        #初始化此轮对话中第一句话图像
        self.getCurrChars()
        #文字显示的位置
        self.textStartX=textStartX
        self.textStartY=textStartY
        #文字显示后英雄的位置
        self.afterTextHeroX=afterTextHeroX
        self.afterTextHeroY=afterTextHeroY
        #触发对话后英雄应该为当前方向站立姿态
        self.hero.currDirection=heroDirection
        self.hero.currIndex=1

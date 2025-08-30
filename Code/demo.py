from BNST7735Driver import BNST7735Driver,BNColor,ScreenSize
from BNSoundPool import BNSoundPool
from BNADKeyboard import keyCode#新加
import machine
from machine import Pin,I2S
import _thread
import utime
import FileUtil as fu
import GameUtil as gu
from GameUtil import Hero
from GameUtil import Scene
from GameUtil import Sprite
from GameUtil import ZDScene
from GameUtil import BagScene
from GameUtil import SelectSkillScene
#======================================================================
#         #触发对话
#         if ec==3:
#            if(not self.isDialog):
#                #此轮对话中每一句话的每个字的编号
#                sentenceList=[
#                   [34,17,30],
#                   [21,108]
#                ]
#                #送入对话信息
#                #后四个参数依次为 对话显示起始坐标 对话后英雄位置、方向
#                self.setDialogInfo(sentenceList,32,16,100,64,0,"ST7735Font.bnbapic")
#======================================================================
#主场景类(继承自场景类)
class MainScene(Scene):
    #事件触发处理方法
    #子类可以实现自己的自定义事件触发处理
    def eventProcess(self,kc):
        #触发事件触发点为英雄底部中央位置
        ec=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w/2)/self.span)]          
        #去子地图
        if ec==1:#进入房间1场景
           #保存英雄位置、方向，以便回来
           self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
           #设置新地图中英雄的位置、方向
           self.hero.x=95
           self.hero.y=230
           self.hero.currDirection=3
           #新场景的精灵列表           
           xxjy=GhostFire([1],80,51,44,True)
           sl=[xxjy]
           #多个精灵就弄多个
           #创建新场景
           house1Scene=House1Scene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,[],
                             "室内1-base.data","室内1-ktg.data","室内1-event.data","室内1-free.data","对话.bnbapic",pics2,zhujue_pics)
           #BNSoundPool.setSpecStart("bz.wav")
           self.sceneStack.append(house1Scene)
           
        if ec==2 and kc==4:#与22号敌人战斗
            if self.hero.hp<10:
                if(not self.isDialog):
                   sentenceList=[
                      [89,51,10,121,18]
                   ]
                   self.setDialogInfo(sentenceList,32,20,self.hero.x,self.hero.y-20,0,"对话.bnbapic")
            else:
                self.isBattle=True
                print(self.isBattle)
                self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
                self.hero.x=0
                self.hero.y=0
                self.hero.currDirection=2
                zdScene=BattleScene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,battlepics,"战斗提示文本.bnbapic")
                zdScene.currentEnemy=22
                self.sceneStack.append(zdScene)
                
        if ec==3 and kc==4:#开启宝箱界面
            if(not self.isDialog):
                sentenceList=[
                    [100,112,15,9],
                    [19,25,3,7]
                ]
                self.setDialogInfo(sentenceList,40,20,self.hero.x,self.hero.y-20,self.hero.currDirection,"对话.bnbapic")
                self.hero.potion[0]+=1#背包中生命药水加一
        
        if ec==4:#进房间2场景      
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            self.hero.x=105
            self.hero.y=230
            self.hero.currDirection=3
            house2Scene=House2Scene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,[],
                             "室内2-base.data","室内2-ktg.data","室内2-event.data","室内2-free.data","对话.bnbapic",pics2,zhujue_pics)
            self.sceneStack.append(house2Scene)
            
        if ec==5 and kc==4:#开启宝箱界面
            if(not self.isDialog):
                sentenceList=[
                    [100,112,15,9],
                    [42,26,3,7]
                ]
                self.setDialogInfo(sentenceList,40,20,self.hero.x,self.hero.y+20,self.hero.currDirection,"对话.bnbapic")
                self.hero.potion[1]+=1#背包中魔力药水加一
                
        if ec==6:#进主场景3
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            self.hero.x=140
            self.hero.y=20
            self.hero.currDirection=2
            main3Scene=Main3Scene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,[],
                             "室外3-base.data","室外3-ktg.data","室外3-event.data","室外3-free.data","对话.bnbapic",pics,zhujue_pics)
            self.sceneStack.append(main3Scene)
            
        if ec==7:#进主场景2        
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            self.hero.x=40
            self.hero.y=20
            self.hero.currDirection=1
            main2Scene=Main2Scene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,[],
                             "室外2-base.data","室外2-ktg.data","室外2-event.data","室外2-free.data","对话.bnbapic",pics,zhujue_pics)
            self.sceneStack.append(main2Scene)
               
        if ec==8:#进洞穴1场景       
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            self.hero.x=60
            self.hero.y=60
            self.hero.currDirection=2
            caveScene=Cave1Scene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,[],
                             "洞穴1-base.data","洞穴1-ktg.data","洞穴1-event.data","洞穴1-free.data","对话.bnbapic",pics3,zhujue_pics)
            self.sceneStack.append(caveScene)
            
        if ec==9 and kc==4:#与指引者塔莉娅对话
           if(not self.isDialog):
               sentenceList=[
                  [140,90,41,40],
                  [0,152,115,24,8],
                  [43,2,14,39],
                  [53,30]
               ]
               self.setDialogInfo(sentenceList,40,40,self.hero.x,self.hero.y+20,self.hero.currDirection,"对话.bnbapic")       
                
        if kc==5:#进入背包界面
            print("打开了背包")
            self.isKQ=True
            self.hero.visible=True#!!!!!!!!!!!!!!!!!!!!!!!!
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            bagscene=Bagscene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,0,bag_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(bagscene)           
#存档功能========================
#         if ec==3 and kc==4:   |
#             self.saveMe()     |
#             print("存档成功")  |
#         if ec==4 and kc==4:   |
#             self.readSave()   |
#             print("读档成功")  |
#=============================== 
class Main2Scene(Scene):
    def eventProcess(self,kc):        
        ecLeft=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int(self.hero.x/self.span)]#注意缩进
        ecRight=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
        ec=ecLeft
        if ecRight!=0:
            ec=ecRight                 
        if ec==1:#回主场景1
           pos=self.heroPositionStack.pop()
           self.hero.x=pos[0]-10
           self.hero.y=pos[1]
           self.hero.currDirection=pos[2]
           self.freeMEM()
           self.sceneStack.pop()
        
        if ec==2 and kc==4:#与打败过的敌人对话
           if(not self.isDialog):
               sentenceList=[
                  [137,81,132,95],
                  [150,23,28,16,13],
                  [10,145,51,26,0],
                  [4,6,5,],
                  [32,11,60,70],
                  [64,38,35,153,2]
               ]
               self.setDialogInfo(sentenceList,40,40,self.hero.x,self.hero.y+20,self.hero.currDirection,"对话.bnbapic")
               
        if ec==3 and kc==4:#与20号敌人战斗
            if self.hero.hp<10:
                if(not self.isDialog):
                   sentenceList=[
                      [89,51,10,121,18]
                   ]
                   self.setDialogInfo(sentenceList,32,20,self.hero.x,self.hero.y+20,0,"对话.bnbapic")
            else:
                self.isBattle=True
                print(self.isBattle)
                self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
                self.hero.x=0
                self.hero.y=0
                self.hero.currDirection=2
                zdScene=BattleScene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,battlepics,"战斗提示文本.bnbapic")
                zdScene.currentEnemy=20
                self.sceneStack.append(zdScene)
                
        if ec==4 and kc==4:#开启宝箱界面
           if(not self.isDialog):
               sentenceList=[
                  [100,112,15,9],
                  [97,29,3,7]
               ]
               self.setDialogInfo(sentenceList,40,20,self.hero.x,self.hero.y+20,self.hero.currDirection,"对话.bnbapic")
               self.hero.potion[3]+=1
                
        if kc==5:#进入背包界面
            print("打开了背包")
            self.isKQ=True
            self.hero.visible=True#!!!!!!!!!!!!!!!!!!!!!!!!
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            bagscene=Bagscene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,0,bag_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(bagscene)  
class Main3Scene(Scene):
    def eventProcess(self,kc):        
        ecLeft=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int(self.hero.x/self.span)]#注意缩进
        ecRight=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
        ec=ecLeft
        if ecRight!=0:
            ec=ecRight                 
        if ec==1:#回主场景1
           pos=self.heroPositionStack.pop()
           self.hero.x=pos[0]
           self.hero.y=pos[1]-20
           self.hero.currDirection=pos[2]
           self.freeMEM()
           self.sceneStack.pop()
           
        if ec==2:#进房间3场景      
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            self.hero.x=95
            self.hero.y=230
            self.hero.currDirection=3
            house3Scene=House3Scene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,[],
                             "室内3-base.data","室内3-ktg.data","室内3-event.data","室内3-free.data","对话.bnbapic",pics2,zhujue_pics)
            self.sceneStack.append(house3Scene)
            
        if ec==3 and kc==4:#与看井人对话
           if(not self.isDialog):
               sentenceList=[
                  [10,8,43,129],
                  [117,141,110],
                  [67,133,9,10,104],
                  [18,18,18]
               ]
               self.setDialogInfo(sentenceList,40,40,self.hero.x,self.hero.y+20,self.hero.currDirection,"对话.bnbapic")
        
        if ec==4 and kc==4:#与21号敌人战斗
            if self.hero.hp<10:
                if(not self.isDialog):
                   sentenceList=[
                      [89,51,10,121,18]
                   ]
                   self.setDialogInfo(sentenceList,32,20,self.hero.x,self.hero.y-20,0,"对话.bnbapic")
            else:
                self.isBattle=True
                print(self.isBattle)
                self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
                self.hero.x=0
                self.hero.y=0
                self.hero.currDirection=2
                zdScene=BattleScene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,battlepics,"战斗提示文本.bnbapic")
                zdScene.currentEnemy=21
                self.sceneStack.append(zdScene)
                
        if ec==5 and kc==4:#开启宝箱界面           
            if(not self.isDialog):      
                sentenceList=[    
                    [100,112,15,9],
                    [50,46,3,7]
                ]
                self.setDialogInfo(sentenceList,40,20,self.hero.x,self.hero.y-20,self.hero.currDirection,"对话.bnbapic") 
                self.hero.potion[3]+=1
        if ec==6 and kc==4:#与森林冒险者对话
           if(not self.isDialog):
               sentenceList=[
                   [33,86,36,61],
                   [0,149,31],
                   [103,10,22],
                   [17,62,128,105,0],
                   [47,123,69,6,5]
               ]
               self.setDialogInfo(sentenceList,40,40,self.hero.x+30,self.hero.y,self.hero.currDirection,"对话.bnbapic")
        
        if kc==5:#进入背包界面
            print("打开了背包")
            self.isKQ=True
            self.hero.visible=True#!!!!!!!!!!!!!!!!!!!!!!!!
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            bagscene=Bagscene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,0,bag_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(bagscene)  
#===========================================================================
class House1Scene(Scene):
    #事件触发处理方法
    #子类可以实现自己的自定义事件触发处理
    def eventProcess(self,kc):
        #执行精灵动作
        for cp in self.spriteList:
            cp.doAction(kc)
        #若没有有效按键下面的不执行
        #if kc==-1: return            
        ecLeft=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int(self.hero.x/self.span)]
        ecRight=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
        ec=ecLeft
        if ecRight!=0:
            ec=ecRight           
        if ec==1:#返回主场景1
           #事件编号为1，返回
           #恢复英雄位置
           pos=self.heroPositionStack.pop()#pop()返回最后一个元素，并把原列表的最后一个元素删除
           print(pos)
           #英雄位置不能回去时和原来一模一样
           #否则又触发事件进子地图了
           self.hero.x=pos[0]
           self.hero.y=pos[1]+10
           self.hero.currDirection=3
           self.freeMEM()
           BNSoundPool.setSpecStart("dk.wav")
           self.sceneStack.pop()
           
        if ec==2 and kc==4:#与元气少女对话
           if(not self.isDialog):
               sentenceList=[
                   [125,57,39,53,30],
                   [49,21,48,22],
                   [35,15,56,56],
                   [0,17,21,44]
                ]
               self.setDialogInfo(sentenceList,40,40,self.hero.x,self.hero.y+20,self.hero.currDirection,"对话.bnbapic")
               
        if ec==3 and kc==4:#选择技能界面
            skc=SelectSkillscene(self.sceneStack,self.screenWidth,self.screenHeight,self.hero,selectskill_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(skc)
        
        if kc==5:#进入背包界面
            print("打开了背包")
            self.isKQ=True
            self.hero.visible=True#!!!!!!!!!!!!!!!!!!!!!!!!
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            bagscene=Bagscene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,0,bag_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(bagscene)  

class House2Scene(Scene):
    def eventProcess(self,kc):        
        ecLeft=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int(self.hero.x/self.span)]#注意缩进
        ecRight=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
        ec=ecLeft
        
        def appendDialogList(currDialogList):#追加对话方法
            sentenceList.append(currDialogList)
            self.setDialogInfo(sentenceList,40,40,self.hero.x,self.hero.y+10,self.hero.currDirection,"对话.bnbapic")
            
        if ecRight!=0:
            ec=ecRight
        if ec==1:#返回主场景1
           pos=self.heroPositionStack.pop()
           self.hero.x=pos[0]
           self.hero.y=pos[1]+10
           self.hero.currDirection=pos[2]
           self.freeMEM()
           self.sceneStack.pop()
           
        if ec==2 and kc==4:#商人red对话        
            if(not self.isDialog): 
                sentenceList=[                  
                    [2,8,34,45],
                    [19,25,3,7,12],
                ]
                if self.hero.money>=50:
                    self.hero.potion[0]+=1
                    self.hero.money-=50
                    currDialogList=[34,45,33,114]
                    appendDialogList(currDialogList)
                else :
                    currDialogList=[130,139,10,121]
                    appendDialogList(currDialogList)
        if ec==3 and kc==4:#商人blue对话
            if(not self.isDialog):
                sentenceList=[
                    [2,8,34,45],
                    [42,26,3,7,12],
                ]
                if self.hero.money>=50:
                    self.hero.potion[1]+=1
                    self.hero.money-=50
                    currDialogList=[34,45,33,114]
                    appendDialogList(currDialogList)
                else :
                    currDialogList=[130,139,10,121]
                    appendDialogList(currDialogList)
        if ec==4 and kc==4:#商人yellow对话
            if(not self.isDialog):
                sentenceList=[                 
                    [2,8,34,45],
                    [50,46,3,7,12],             
                ]
                if self.hero.money>=100:
                    self.hero.potion[2]+=1
                    self.hero.money-=100
                    currDialogList=[34,45,33,114]
                    appendDialogList(currDialogList)
                else :
                    currDialogList=[130,139,10,121]
                    appendDialogList(currDialogList)
        if ec==5 and kc==4:#商人purple对话        
            if(not self.isDialog):
                sentenceList=[
                    [2,8,34,45],
                    [97,29,3,7,12],
                ]
                if self.hero.money>=150:
                    self.hero.potion[3]+=1
                    self.hero.money-=150
                    currDialogList=[34,45,33,114]
                    appendDialogList(currDialogList)
                else :
                    currDialogList=[130,139,10,121]
                    appendDialogList(currDialogList)      
                
        if kc==5:#进入背包界面
            print("打开了背包")
            self.isKQ=True
            self.hero.visible=True#!!!!!!!!!!!!!!!!!!!!!!!!
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            bagscene=Bagscene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,0,bag_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(bagscene)  
    
class House3Scene(Scene):
    def eventProcess(self,kc):        
        ecLeft=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int(self.hero.x/self.span)]#注意缩进
        ecRight=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
        ec=ecLeft
        if ecRight!=0:
            ec=ecRight
        if ec==1:#返回主场景3
            pos=self.heroPositionStack.pop()
            self.hero.x=pos[0]
            self.hero.y=pos[1]+10
            self.hero.currDirection=pos[2]
            self.freeMEM()
            self.sceneStack.pop()
        if ec==2 and kc==4:#与藏宝者对话
           if(not self.isDialog):
               sentenceList=[
                   [11,28,16,63],
                   [127,52,0,27,99],
                   [108,113,2,29],
                   [106,23,0,136],
                   [24,91,2,14]
                ]
               self.setDialogInfo(sentenceList,40,40,self.hero.x,self.hero.y+20,self.hero.currDirection,"对话.bnbapic")
        if ec==3 and kc==4:#开启宝箱界面
            if(not self.isDialog):
                sentenceList=[               
                    [100,112,15,9],
                    [50,46,3,7],
                    [97,29,3,7]
                ]
                self.setDialogInfo(sentenceList,40,20,self.hero.x-20,self.hero.y,self.hero.currDirection,"对话.bnbapic") 
                self.hero.potion[2]+=2
                self.hero.potion[3]+=2
                
        if kc==5:#进入背包界面
            print("打开了背包")
            self.isKQ=True
            self.hero.visible=True#!!!!!!!!!!!!!!!!!!!!!!!!
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            bagscene=Bagscene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,0,bag_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(bagscene)  
#=============================================================================
class Cave1Scene(Scene):
    def eventProcess(self,kc):        
        ecLeft=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int(self.hero.x/self.span)]#注意缩进
        ecRight=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
        ec=ecLeft
        if ecRight!=0:
            ec=ecRight           
       # ec=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w/2)/self.span)]       
        if ec==1:#回主场景1
            pos=self.heroPositionStack.pop()
            self.hero.x=pos[0]
            self.hero.y=pos[1]+10
            self.hero.currDirection=2
            self.freeMEM()
#            BNSoundPool.setSpecStart("dk.wav")
            self.sceneStack.pop()
        if ec==2:#进入洞穴场景2
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            self.hero.x=40
            self.hero.y=230
            self.hero.currDirection=2
            caveScene2=Cave2Scene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,[],
                             "洞穴2-base.data","洞穴2-ktg.data","洞穴2-event.data","洞穴2-free.data","对话.bnbapic",pics3,zhujue_pics)
            self.sceneStack.append(caveScene2)
        if ec==3 and kc==4:#开启宝箱界面
            if(not self.isDialog):
                sentenceList=[               
                    [100,112,15,9],
                    [19,25,3,7]
                ]
                self.setDialogInfo(sentenceList,40,20,self.hero.x,self.hero.y+20,self.hero.currDirection,"对话.bnbapic") 
                self.hero.potion[0]+=1  
        if ec==4 and kc==4:#17号敌人战斗
            if self.hero.hp<10:
                if(not self.isDialog):
                   sentenceList=[
                      [89,51,10,121,18]
                   ]
                   self.setDialogInfo(sentenceList,32,20,self.hero.x+20,self.hero.y,0,"对话.bnbapic")
            else:
                self.isBattle=True
                print(self.isBattle)
                self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
                self.hero.x=0
                self.hero.y=0
                self.hero.currDirection=2
                zdScene=BattleScene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,battlepics,"战斗提示文本.bnbapic")
                zdScene.currentEnemy=17
                self.sceneStack.append(zdScene)
        if ec==5 and kc==4:#与洞穴好心人对话
            if(not self.isDialog):
                sentenceList=[
                    [101,68,16,22],
                    [109,102,98,0],
                    [8,4,126,39],
                    [53,30]
                ]
                self.setDialogInfo(sentenceList,40,40,self.hero.x-20,self.hero.y,self.hero.currDirection,"对话.bnbapic")
                
        if kc==5:#进入背包界面
            print("打开了背包")
            self.isKQ=True
            self.hero.visible=True#!!!!!!!!!!!!!!!!!!!!!!!!
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            bagscene=Bagscene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,0,bag_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(bagscene)  
            
class Cave2Scene(Scene):
    def eventProcess(self,kc):        
        ecLeft=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int(self.hero.x/self.span)]#注意缩进
        ecRight=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
        ec=ecLeft
        if ecRight!=0:
            ec=ecRight               
        if ec==1:#回洞穴场景1
            pos=self.heroPositionStack.pop()
            self.hero.x=pos[0]
            self.hero.y=pos[1]+10
            self.hero.currDirection=2
            self.freeMEM()
            self.sceneStack.pop()
        if ec==2 and kc==4:#18号敌人战斗
            if self.hero.hp<10:
                if(not self.isDialog):
                   sentenceList=[
                      [89,51,10,121,18]
                   ]
                   self.setDialogInfo(sentenceList,32,20,self.hero.x,self.hero.y+20,0,"对话.bnbapic")
            else:
                self.isBattle=True
                print(self.isBattle)
                self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
                self.hero.x=0
                self.hero.y=0
                self.hero.currDirection=2
                zdScene=BattleScene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,battlepics,"战斗提示文本.bnbapic")
                zdScene.currentEnemy=18
                self.sceneStack.append(zdScene)
        if ec==3 and kc==4:#开启宝箱界面
            if(not self.isDialog):
                sentenceList=[               
                    [100,112,15,9],
                    [42,26,3,7]
                ]
                self.setDialogInfo(sentenceList,40,20,self.hero.x,self.hero.y+20,self.hero.currDirection,"对话.bnbapic") 
                self.hero.potion[1]+=1
        if ec==4:#进入洞穴场景4
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            self.hero.x=20
            self.hero.y=130
            self.hero.currDirection=2
            caveScene4=Cave4Scene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,[],
                             "洞穴4-base.data","洞穴4-ktg.data","洞穴4-event.data","洞穴4-free.data","对话.bnbapic",pics3,zhujue_pics)
            self.sceneStack.append(caveScene4)           
        if ec==5:#进入洞穴场景3
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            self.hero.x=20
            self.hero.y=260
            self.hero.currDirection=2
            caveScene3=Cave3Scene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,[],
                             "洞穴3-base.data","洞穴3-ktg.data","洞穴3-event.data","洞穴3-free.data","对话.bnbapic",pics3,zhujue_pics)
            self.sceneStack.append(caveScene3)
        
        if kc==5:#进入背包界面
            print("打开了背包")
            self.isKQ=True
            self.hero.visible=True#!!!!!!!!!!!!!!!!!!!!!!!!
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            bagscene=Bagscene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,0,bag_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(bagscene)
            
class Cave3Scene(Scene):
    def eventProcess(self,kc):        
        ecLeft=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int(self.hero.x/self.span)]#注意缩进
        ecRight=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
        ec=ecLeft
        if ecRight!=0:
            ec=ecRight              
        if ec==1:#回洞穴场景2      
            pos=self.heroPositionStack.pop()
            self.hero.x=pos[0]
            self.hero.y=pos[1]+10
            self.hero.currDirection=2
            self.freeMEM()
            self.sceneStack.pop()
        if ec==2 and kc==4:#开启宝箱界面
            if(not self.isDialog):
                sentenceList=[               
                    [100,112,15,9],
                    [19,25,3,7],
                    [42,26,3,7]
                ]
                self.setDialogInfo(sentenceList,40,20,self.hero.x,self.hero.y-20,self.hero.currDirection,"对话.bnbapic") 
                self.hero.potion[0]+=1
                self.hero.potion[1]+=1
        if ec==3 and kc==4:#23号敌人战斗
            if self.hero.hp<10:
                if(not self.isDialog):
                   sentenceList=[
                      [89,51,10,121,18]
                   ]
                   self.setDialogInfo(sentenceList,32,20,self.hero.x,self.hero.y-20,0,"对话.bnbapic")
            else:
                self.isBattle=True
                print(self.isBattle)
                self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
                self.hero.x=0
                self.hero.y=0
                self.hero.currDirection=2
                zdScene=BattleScene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,battlepics,"战斗提示文本.bnbapic")
                zdScene.currentEnemy=22
                self.sceneStack.append(zdScene)
        if kc==5:#进入背包界面
            print("打开了背包")
            self.isKQ=True
            self.hero.visible=True#!!!!!!!!!!!!!!!!!!!!!!!!
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            bagscene=Bagscene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,0,bag_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(bagscene)
            
class Cave4Scene(Scene):
    def eventProcess(self,kc):        
        ecLeft=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int(self.hero.x/self.span)]#注意缩进
        ecRight=self.mapSJH[int((self.hero.y+self.hero.h-1)/self.span)][int((self.hero.x+self.hero.w-1)/self.span)]
        ec=ecLeft
        if ecRight!=0:
            ec=ecRight                 
        if ec==1:#回洞穴场景2
            pos=self.heroPositionStack.pop()
            self.hero.x=pos[0]
            self.hero.y=pos[1]+10
            self.hero.currDirection=2
            self.freeMEM()
            self.sceneStack.pop()
           
        if ec==2 and kc==4:#19号敌人战斗
            if self.hero.hp<10:
                if(not self.isDialog):
                   sentenceList=[
                      [89,51,10,121,18]
                   ]
                   self.setDialogInfo(sentenceList,32,20,self.hero.x,self.hero.y+20,0,"对话.bnbapic")
            else:
                self.isBattle=True
                print(self.isBattle)
                self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
                self.hero.x=0
                self.hero.y=0
                self.hero.currDirection=2
                zdScene=BattleScene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,battlepics,"战斗提示文本.bnbapic")
                zdScene.currentEnemy=19
                self.sceneStack.append(zdScene)
        if ec==3 and kc==4:#开启宝箱界面
            if(not self.isDialog):
                sentenceList=[               
                    [100,112,15,9],
                    [19,25,3,7],
                    [42,26,3,7]
                ]
                self.setDialogInfo(sentenceList,40,20,self.hero.x,self.hero.y+20,self.hero.currDirection,"对话.bnbapic") 
                self.hero.potion[0]+=1
                self.hero.potion[1]+=1
        if kc==5:#进入背包界面
            print("打开了背包")
            self.isKQ=True
            self.hero.visible=True#!!!!!!!!!!!!!!!!!!!!!!!!
            self.heroPositionStack.append([self.hero.x,self.hero.y,self.hero.currDirection])
            bagscene=Bagscene(self.sceneStack,self.heroPositionStack,self.screenWidth,self.screenHeight,self.hero,0,bag_pics,"战斗提示文本.bnbapic")
            self.sceneStack.append(bagscene)  
#=============================================================================
class Fire(Sprite):
      def __init__(self,picIndexList,delay,x,y,isShow):
          super(Fire,self).__init__(picIndexList,delay,x,y,isShow)
          self.currPY=90
      def doAction(self,kc):          
          if(not self.isShow):return         
          tempTime=utime.ticks_ms()
          if tempTime-self.currStartTime<self.delay:
             return
          else:
            self.currStartTime=utime.ticks_ms()            
          self.x=self.x+self.currPY
          if self.x>300:
             self.currPY=-2#调整self.x的位置
          elif self.x<200:
             self.currPY=2
class GhostFire(Sprite):
    def __init__(self,picIndexList,delay,x,y,isShow):
        super(GhostFire,self).__init__(picIndexList,delay,x,y,isShow)
        self.currPY=1.5
    #精灵执行动作的方法
    def doAction(self,kc):
        if(not self.isShow):return
        #获取当前时间
        tempTime=utime.ticks_ms()
        #若当前动作播放时间没有到
        if tempTime-self.currStartTime<self.delay:
            return
        else:
           self.currStartTime=utime.ticks_ms()
        #执行一步动作
        self.x=self.x+self.currPY
        if self.x>90:
            self.currPY=-1.5
        elif self.x<51:
            self.currPY=1.5
#======================================================================
class SelectSkillscene(SelectSkillScene):
    def eventProcess(self,kc):      
#          if self.choicex==113 and self.choicey==48 and kc==5:
        if self.choicex==124 and self.choicey==64 and kc==4:
            self.hero.y+=20
            print("成功退出技能页面！")
            self.sceneStack.pop()
#=======================================================================
class Bagscene(BagScene):
    def eventProcess(self,kc):
#         bnsd.drawText(str(self.hero.hp)+"/"+str(self.hero.zonghp),BNColor(255,0,0),25,26)
#         bnsd.drawText(str(self.hero.mp)+"/"+str(self.hero.totalMp),BNColor(0,0,255),25,37)
        self.heroPositionStack=heroPositionStack
        def returnStack(sceneStack):
            self.sceneStack=sceneStack
            self.sceneStack.pop()
            return self.sceneStack[-1]
        def fanhui():
            pos=self.heroPositionStack[0]
            print(pos)
            return pos
        def jinengduqu():
            string=""
            for i,m in enumerate( self.hero.skill_location1):
                for j,n in enumerate( skill_pics):
                    if m==n: 
                        string+=str(j+1)
                        string+="\n"
            return (string)
        def jinengduqu2():
            string=""
            for i,m in enumerate( self.hero.skill_location2):
                for j,n in enumerate( skill_pics):
                    if m==n: 
                        string+=str(j+1)
                        string+="\n"
            return (string)
        if BagScene.choiceX==100 and BagScene.choiceY==0 and self.isKQ :#1行1列物品使用（生命药水）
            bnsd.drawText(str(self.hero.potion[0]),BNColor(255,255,255),86,11)
            if kc==4 and self.hero.potion[0]>0:
                if float((self.hero.totalHp-self.hero.hp)/self.hero.totalHp)<0.3:
                    self.hero.hp=self.hero.totalHp
                else:
                    self.hero.hp+=int(self.hero.totalHp*0.3)
                self.hero.potion[0]-=1
                utime.sleep(0.25)
            elif self.hero.potion[0]<=0:
                bnsd.drawText("0",BNColor(255,255,255),86,11)
        if BagScene.choiceX==100 and BagScene.choiceY==20 and self.isKQ :#2行1列物品使用（魔力药水）
            bnsd.drawText(str(self.hero.potion[1]),BNColor(255,255,255),86,31)
            if kc==4 and self.hero.potion[1]>0:
                if float((self.hero.totalMp-self.hero.mp)/self.hero.totalMp)<0.3:
                    self.hero.mp=self.hero.totalMp
                else:
                    self.hero.mp+=int(self.hero.totalMp*0.3)
                self.hero.potion[1]-=1
                utime.sleep(0.25)
            elif self.hero.potion[1]<=0:
                bnsd.drawText("0",BNColor(255,255,255),86,31)
        if BagScene.choiceX==100 and BagScene.choiceY==40 and self.isKQ :#3行1列物品使用（经验药水）
            bnsd.drawText(str(self.hero.potion[2]),BNColor(255,255,255),86,51)
            if kc==4 and self.hero.potion[2]>0:
                self.hero.experience+=50
                self.hero.potion[2]-=1
                utime.sleep(0.25)
            elif self.hero.potion[2]<=0:
                bnsd.drawText("0",BNColor(255,255,255),86,51)
            hero.Uplevel() 
        if BagScene.choiceX==120 and BagScene.choiceY==0 and self.isKQ :#1行2列物品使用（全能药水）
            bnsd.drawText(str(self.hero.potion[3]),BNColor(255,255,255),144,11)
            if kc==4 and self.hero.potion[3]>0:
                self.hero.attack+=6
                self.hero.defense+=3
                self.hero.potion[3]-=1
                utime.sleep(0.25)
            elif self.hero.potion[3]<=0:
                bnsd.drawText("0",BNColor(255,255,255),144,11)        
        if BagScene.choiceX==120 and BagScene.choiceY==20 and self.isKQ :#2行2列物品使用（强击药剂）
            bnsd.drawText(str(self.hero.potion[4]),BNColor(255,255,255),144,31)
            if kc==4 and self.hero.potion[4]>0:
                self.hero.attack+=3
                self.hero.potion[4]-=1
                utime.sleep(0.25)
            elif self.hero.potion[4]<=0:
                bnsd.drawText("0",BNColor(255,255,255),144,31)           
        if BagScene.choiceX==120 and BagScene.choiceY==40 and self.isKQ :#3行2列物品使用（坚韧药剂）
            bnsd.drawText(str(self.hero.potion[2]),BNColor(255,255,255),144,51)
            if kc==4 and self.hero.potion[5]>0:
                self.hero.defense+=1
                self.hero.potion[5]-=1
                utime.sleep(0.25)
            elif self.hero.potion[5]<=0:
                bnsd.drawText("0",BNColor(255,255,255),144,51)
        if BagScene.choiceX==120 and BagScene.choiceY==60 and self.isKQ and kc==4:#退出背包
            self.hero.visible=True
            self.sceneStack.pop()
            self.isKQ=False
        if BagScene.choiceX==100 and BagScene.choiceY==60 and self.isKQ and kc==4 :#背包存档
            c=True
            weizhi_y=0
            while c:
                kc=keyCode(adcIn)
                if kc==5:
                    sentenceList=[
                            [90,92,5,53]
                        ]
                    self.setDialogInfo(sentenceList,40,20,0,0,0,"战斗提示文本.bnbapic")
                bnsd.drawPic(0,0,startpics[1])#存档界面
                bnsd.drawPic(36,18+weizhi_y,startpics[2])#指向箭头
                bnsd.show()
                if kc==2:
                    if save[0]==True:
                        save[0]=False
                        save[1]=True
                        weizhi_y+=20
                    elif save[1]==True:
                        
                        save[1]=False
                        save[2]=True
                        weizhi_y+=20
                    utime.sleep(0.25)
                if kc==0:
                    if save[2]==True:
                        save[2]=False
                        save[1]=True
                        weizhi_y-=20
                    elif save[1]==True:
                        save[1]=False
                        save[0]=True
                        weizhi_y-=20
                    utime.sleep(0.25)
                if kc==4 and save[0]==True :
                    f=open(r"cundang1.txt","w")
                    f.write(str(fanhui())+"\n")
                    f.write(jinengduqu())
                    f.write(jinengduqu2())
                    for m in self.hero.potion:
                        f.write(str(m)+"\n")
                        print(m)
                    f.write(str(self.hero.hp)+"\n")
                    f.write(str(self.hero.mp)+"\n")
                    f.write(str(self.hero.totalHp)+"\n")
                    f.write(str(self.hero.totalMp)+"\n")
                    f.write(str(self.hero.experience)+"\n")
                    f.write(str(self.hero.level)+"\n")
                    f.write(str(self.hero.attack)+"\n")
                    f.write(str(self.hero.defense)+"\n")
                    f.write(str(self.hero.money)+"\n")
                    print(1)
                    f.close()
                    weizhi_y=0
                if kc==4 and save[1]==True :
                    f=open(r"cundang2.txt","w")
                    f.write(str(fanhui())+"\n")
                    f.write(jinengduqu())
                    f.write(jinengduqu2())
                    for m in self.hero.potion:
                        f.write(str(m)+"\n")
                        print(m)
                    f.write(str(self.hero.hp)+"\n")
                    f.write(str(self.hero.mp)+"\n")
                    f.write(str(self.hero.totalHp)+"\n")
                    f.write(str(self.hero.totalMp)+"\n")
                    f.write(str(self.hero.experience)+"\n")
                    f.write(str(self.hero.level)+"\n")
                    f.write(str(self.hero.attack)+"\n")
                    f.write(str(self.hero.defense)+"\n")
                    f.write(str(self.hero.money)+"\n")
                    print(2)
                    f.close()
                    weizhi_y=0
                if kc==4 and save[2]==True :
                    f=open(r"cundang3.txt","w")
                    f.write(str(fanhui())+"\n")
                    f.write(jinengduqu())
                    f.write(jinengduqu2())
                    f.write(str(self.hero.money)+"\n")
                    for m in self.hero.potion:
                        f.write(str(m)+"\n")
                        print(m)
                    print(3)
                    f.write(str(self.hero.hp)+"\n")
                    f.write(str(self.hero.mp)+"\n")
                    f.write(str(self.hero.totalHp)+"\n")
                    f.write(str(self.hero.totalMp)+"\n")
                    f.write(str(self.hero.experience)+"\n")
                    f.write(str(self.hero.level)+"\n")
                    f.write(str(self.hero.attack)+"\n")
                    f.write(str(self.hero.defense)+"\n")
                    f.write(str(self.hero.money)+"\n")
                    weizhi_y=-60
                    f.close()                            
                if kc==5:
                    break
        if self.tiaozhuanzhi==28: 
             f=open(r"cundang1.txt","r")
             pos1=f.readline()
             pos2=pos1[1:len(pos1)]
             pos3=pos2[0:len(pos2)-2]
             pos=pos3.split(",")
             print(123455678)
             self.hero.x=int(pos[0])
             self.hero.y=int(pos[1])
             self.hero.currDirection=int(pos[2])
             hero1=Hero(zhujue_pics,[0,1,2,3,4,5,6,7,8,9,10,11],self.hero.x,self.hero.y,self.hero.currDirection,skill_pics)
             #已选技能
             hero1.skill_location1=[skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],
                                  skill_pics[int(f.readline())-1]]
             #未选择技能
             hero1.skill_location2=[skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],
                                  skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1]
                                    ,skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1]]
             hero1.potion=[int(f.readline()),int(f.readline()),int(f.readline()),int(f.readline()),int(f.readline()),int(f.readline())]
             hero1.hp=int(f.readline())
             hero1.mp=int(f.readline())
             hero1.totalHp=int(f.readline())
             hero1.totalMp=int(f.readline())
             hero1.experience=int(f.readline())
             hero1.level=int(f.readline())
             hero1.attack=int(f.readline())
             hero1.defence=int(f.readline())
             hero1.money=int(f.readline())
             mainScene=MainScene(sceneStack,heroPositionStack,ScreenSize[1],ScreenSize[0],hero1,[],"室外1-base.data","室外1-ktg.data",
                    "室外1-event.data","室外1-free.data","ST7735Font.bnbapic",pics,zhujue_pics)
             sceneStack.append(mainScene)
             bnsd.show()
             print(mainScene.hero.x)
             f.close()
        if self.tiaozhuanzhi==29: 
             f=open(r"cundang2.txt","r")
             pos1=f.readline()
             pos2=pos1[1:len(pos1)]
             pos3=pos2[0:len(pos2)-2]
             pos=pos3.split(",")
             self.hero.x=int(pos[0])
             self.hero.y=int(pos[1])
             self.hero.currDirection=int(pos[2])
             hero1=Hero(zhujue_pics,[0,1,2,3,4,5,6,7,8,9,10,11],self.hero.x,self.hero.y,self.hero.currDirection,skill_pics)
             hero1.skill_location1=[skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],
                                  skill_pics[int(f.readline())-1]]
             hero1.skill_location2=[skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],
                                  skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1]
                                    ,skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1]]
             hero1.potion=[int(f.readline()),int(f.readline()),int(f.readline()),int(f.readline()),int(f.readline()),int(f.readline())]
             hero1.hp=int(f.readline())
             hero1.mp=int(f.readline())
             hero1.totalHp=int(f.readline())
             hero1.totalMp=int(f.readline())
             hero1.experience=int(f.readline())
             hero1.level=int(f.readline())
             hero1.attack=int(f.readline())
             hero1.defence=int(f.readline())
             hero1.money=int(f.readline())
             mainScene=MainScene(sceneStack,heroPositionStack,ScreenSize[1],ScreenSize[0],hero1,[],"室外1-base.data","室外1-ktg.data",
                    "室外1-event.data","室外1-free.data","ST7735Font.bnbapic",pics,zhujue_pics)
             sceneStack.append(mainScene)

             bnsd.show()
             f.close()
        if self.tiaozhuanzhi==30: 
             f=open(r"cundang3.txt","r")
             pos1=f.readline()
             pos2=pos1[1:len(pos1)]
             pos3=pos2[0:len(pos2)-2]
             pos=pos3.split(",")
             self.hero.x=int(pos[0])
             self.hero.y=int(pos[1])
             self.hero.currDirection=int(pos[2])
             hero1=Hero(zhujue_pics,[0,1,2,3,4,5,6,7,8,9,10,11],self.hero.x,self.hero.y,self.hero.currDirection,skill_pics)
             hero1.skill_location1=[skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],
                                  skill_pics[int(f.readline())-1]]
             hero1.skill_location2=[skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],
                                  skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1]
                                    ,skill_pics[int(f.readline())-1],skill_pics[int(f.readline())-1]]
             hero1.potion=[int(f.readline()),int(f.readline()),int(f.readline()),int(f.readline()),int(f.readline()),int(f.readline())]
             hero1.hp=int(f.readline())
             hero1.mp=int(f.readline())
             hero1.totalHp=int(f.readline())
             hero1.totalMp=int(f.readline())
             hero1.experience=int(f.readline())
             hero1.level=int(f.readline())
             hero1.attack=int(f.readline())
             hero1.defence=int(f.readline())
             hero1.money=int(f.readline())
             mainScene=MainScene(sceneStack,heroPositionStack,ScreenSize[1],ScreenSize[0],hero1,[],"室外1-base.data","室外1-ktg.data",
                    "室外1-event.data","室外1-free.data","ST7735Font.bnbapic",pics,zhujue_pics)
             sceneStack.append(mainScene)
             bnsd.show()
             f.close()        
#=============================================================================
class BattleScene(ZDScene):
    def eventProcess(self,kc):
        if kc==5 and self.isBattle: 
            #键值为5，退出战斗界面（逃跑）
            self.wantExit=True
            if(self.wantExit):
               sentenceList=[
                  [95,106,61,127,69]
               ]
               self.setDialogInfo(sentenceList,32,20,100,64,0,"战斗提示文本.bnbapic")
               if self.control:
                   self.control=False
                   return              
            else:
                 return
            pos=self.heroPositionStack.pop()
            #英雄位置不能回去时和原来一模一样
            #否则又触发事件进子地图了
            self.hero.x=pos[0]
            self.hero.y=pos[1]+5
            self.hero.currDirection=pos[2]-1
            #战斗状态保存
            self.hero.hp=self.heroHp
            self.hero.mp=self.heroMp
            self.sceneStack.pop()
            self.isBattle=False
        elif  self.mustexit:
            #战斗失败强行退出
            pos=self.heroPositionStack.pop()
            self.hero.x=pos[0]
            self.hero.y=pos[1]+5
            self.hero.currDirection=pos[2]-1
            #战斗状态保存
            self.hero.hp=self.heroHp
            self.hero.mp=self.heroMp
            self.sceneStack.pop()
            self.mustexit=False

#======================================================================        
#设置当前CPU工作频率(默认160MHz)
machine.freq(240000000)
#声音池相关初始化=======================================================
#I2S所需管脚
#数据时钟(某宝模块BCLK)
sck_pin = Pin(21)
#帧时钟(某宝模块LRC)
ws_pin = Pin(22)
#数据(某宝模块DIN)
sd_pin = Pin(27)
audioOutI2S = I2S(
    #I2S编号
    1,  
    #I2S所需管脚
    sck=sck_pin, ws=ws_pin, sd=sd_pin,
    #设置为发送模式（对应于音频播放）
    mode=I2S.TX,
    #采样深度（即每个采样的比特数）
    bits=16,
    #设置为单声道
    format=I2S.MONO,# MONO STEREO
    #采样率
    rate=8000,
    #内部缓存字节数
    ibuf=4096)

#初始化声音池
BNSoundPool.init(audioOutI2S)
#加载声音
#第1个参数为WAV文件名称
#第2个参数为音频是否循环播放
#第3个参数为音频是否暂停
#注意加载后音频都处于非开始状态，需要开始后才会播放
BNSoundPool.load("bz.wav",False,False)
BNSoundPool.load("dk.wav",False,False)
#======================================================================   
def soundTask():
    while True:
        BNSoundPool.doPlay()
_thread.start_new_thread(soundTask, ())
#======================================================================   
#=======================================================声音池相关初始化
#五键键盘对应的IO口
adcIn=machine.ADC(Pin(34))
adcIn.atten(machine.ADC.ATTN_11DB)
#创建屏幕驱动对象
bnsd=BNST7735Driver(4,13,32,2)
#====================================================================== #加载图集
startpics=fu.loadPics("开始界面.bnbapic")
battlepics=fu.loadPics("战斗场景.bnbapic")
flashpics=fu.loadPics("动画.bnbapic")

pics=fu.loadPics("室外.bnbapic")
pics2=fu.loadPics("室内.bnbapic")
pics3=fu.loadPics("洞穴.bnbapic")

zhujue_pics=fu.loadPics("主角.bnbapic")#向上兼容
sprite_fire_pics=fu.loadPics("主角.bnbapic")
bag_pics=fu.loadPics("背包.bnbapic")
skill_pics=fu.loadPics("技能大全.bnbapic")
selectskill_pics=fu.loadPics("选择技能.bnbapic")
#======================================================================   
#FPS计算辅助计数器
FPSCount=0
sceneStack=[]#场景栈

heroPositionStack=[]#英雄位置栈

hero=Hero(zhujue_pics,[0,1,2,3,4,5,6,7,8,9,10,11],230,110,2,skill_pics)#创建英雄对象

# sprite_fire=Fire([9,10,11,3,4,5,0,1,2,6,7,8],50,300,160,True)
# sf_l=[sprite_fire]
# 创建主场景对象
mainScene=MainScene(sceneStack,heroPositionStack,ScreenSize[1],ScreenSize[0],hero,[],"室外1-base.data","室外1-ktg.data",
                    "室外1-event.data","室外1-free.data","对话.bnbapic",pics,zhujue_pics)
sceneStack.append(mainScene)
#FPS计算用
startT=utime.ticks_ms()
#===================================================================
newgame=True#当前默认选择新存档，false为读取存档
weizhi_y=0
a=False#显示开始界面1
b=False#显示游戏界面
c=False#显示开始界面2

count=0
for i in range(38):
    bnsd.drawPic(0,0,flashpics[i])
    bnsd.show()
    bnsd.clear(BNColor(255,255,255))
    utime.sleep(0.15)
    count=count+1
    if count==38: 
        bnsd.clear(BNColor(0,0,0))
        a=True
        break
        
while a:
    kc=keyCode(adcIn)#这个放在循环里面
    bnsd.drawPic(0,0,startpics[0])
    bnsd.drawPic(36,45+weizhi_y,startpics[2])
    if kc==2 and newgame==True:
        weizhi_y+=18
        newgame=False
    elif kc==0 and newgame==False:
        weizhi_y-=18
        newgame=True
    bnsd.show()
    bnsd.clear(BNColor(255,255,255))
    utime.sleep(0.2)
    if kc==4 and newgame==True:
        a=False
        b=True
        break
    elif kc==4 and newgame==False:
        a=False
        c=True
        weizhi_y-=38
        break
save=[True,False,False] #三个存档的选中状态
while c:
    kc=keyCode(adcIn)
    bnsd.drawPic(0,0,startpics[1])
    bnsd.drawPic(36,36+weizhi_y,startpics[2])#箭头
    bnsd.show()
    if kc==2:
        if save[0]==True:
            save[0]=False
            save[1]=True
            weizhi_y+=20
        elif save[1]==True:
            save[1]=False
            save[2]=True
            weizhi_y+=20
    if kc==0:
        if save[2]==True:
            save[2]=False
            save[1]=True
            weizhi_y-=20
        elif save[1]==True:
            save[1]=False
            save[0]=True
            weizhi_y-=20
    utime.sleep(0.2)
    def dudang(kc):
        if save[0]==True and kc==5:
            c=False
            return 28
        elif save[1]==True and kc==5:
            c=False
            return 29
        elif save[2]==True and kc==5:
            c=False
            return 30      
    if kc==5:
        tiaozhuanzhi=dudang(kc)
        bagscene=Bagscene(sceneStack,heroPositionStack,ScreenSize[1],ScreenSize[0],hero,tiaozhuanzhi,bag_pics)
        sceneStack.append(bagscene)
        print(tiaozhuanzhi)
        b=True
        break       
#===================================================================#游戏主循环
while b:
    #time.sleep(0.5)这个降低整体的帧率
    #获取当前场景
    currScene=sceneStack[len(sceneStack)-1]
    #绘制当前场景
    currScene.drawScene(bnsd,0,adcIn)   
    #处理按键事件
    currScene.processKey(adcIn)
    #显示画面   
    bnsd.show()
    #utime.sleep_ms(100)
    #FPS计算
    FPSCount=FPSCount+1
    if(FPSCount==100):
        FPSCount=0
        totalT=utime.ticks_ms()-startT
        startT=utime.ticks_ms()
        print("FPS:",1000.0/(totalT/100))
        
        
        
        

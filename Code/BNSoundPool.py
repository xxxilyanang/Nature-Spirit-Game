import time
import os

class BNSoundPool:
    @classmethod
    def init(cls,audioOutI2S):
        #各个音轨的音频采样列表
        cls.samplesList={}
        #各个音轨的音频采样目前播放采样索引
        cls.sampleIndexList={}
        #各个音轨是否是循环播放
        cls.loopList={}
        #各个音轨是否暂停
        cls.pauseList={}
        #音轨名称列表
        cls.wavNames=[]
        #混音后数据缓冲
        cls.outSampleCount=1024
        cls.outDataBytes=cls.outSampleCount*2
        cls.wavSamplesBuf = bytearray(cls.outDataBytes)
        cls.wavSamplesBufMV=memoryview(cls.wavSamplesBuf)

        #用于音频播放的I2S对象
        cls.audioOutI2S = audioOutI2S      
    
    @classmethod
    def load(cls,fname,isLoop,isPause):
        wavFile = open(fname,"rb")
        wavFile.seek(44)
        sdata=wavFile.read()
        wavFile.close()
        listCurr=[]
        for i in range(len(sdata)/2):
            byteLA=sdata[i*2]
            byteHA=sdata[i*2+1]
            tempVA=byteHA<<8|byteLA
            listCurr.append(tempVA)        
        cls.samplesList[fname]=listCurr;
        cls.sampleIndexList[fname]=-1
        cls.loopList[fname]=isLoop
        cls.pauseList[fname]=isPause
        cls.wavNames.append(fname)
   
    @classmethod
    def setSpecLoop(cls,fname,isLoop):
        cls.loopList[fname]=isLoop
    
    @classmethod
    def setSpecPause(cls,fname,isPause):
        cls.pauseList[fname]=isPause
    
    @classmethod
    def setSpecStart(cls,fname):
        cls.sampleIndexList[fname]=0
    
    @classmethod
    def doPlay(cls):
        #初始化本轮需要输出的音频样本列表
        #初始值全为0
        outSampleList=[0]*cls.outSampleCount
        #本轮需要播放的音轨文件名列表
        #即当前样本索引不为负数的
        needPlay=[]
        for currName in cls.wavNames:
            if(cls.sampleIndexList[currName]>=0 and (not cls.pauseList[currName])):
                needPlay.append(currName)
        
        if(len(needPlay)==0):
            time.sleep_ms(100)
            return
        
        #遍历每一个输出样本
        for i in range(cls.outSampleCount):
            #扫描声音列表的每一个声音，向混音音频中叠加
            for currName in needPlay:
                #当前音轨采样列表
                listCurr=cls.samplesList[currName]
                #若当前音轨已经播放完毕
                if(cls.sampleIndexList[currName]<0):
                    continue
                #若当前音轨当前样本索引在允许范围内
                if(cls.sampleIndexList[currName]<len(listCurr)-cls.outSampleCount*4):  #<---------------------------------                  
                    #将当前音轨当前样本叠加进输出
                    outSampleList[i]=outSampleList[i]+listCurr[cls.sampleIndexList[currName]]
                    #将当前音轨当前样本索引加1
                    cls.sampleIndexList[currName]=cls.sampleIndexList[currName]+1
                #若当前音轨当前样本索引不在允许范围内
                else:
                    #若是需要循环播放的
                    if(cls.loopList[currName]):
                        cls.sampleIndexList[currName]=0
                    #若不是需要循环播放的
                    else:
                        needPlay.remove(currName)
                        cls.sampleIndexList[currName]=-1                        

        #将所有样本变为字节数据送入缓冲
        for i in range(cls.outSampleCount):
            tempV=outSampleList[i]
            cls.wavSamplesBufMV[i*2]=tempV&0x00FF
            cls.wavSamplesBufMV[i*2+1]=(tempV&0xFF00)>>8
        #播放音频
        try:
            #如果当前音频数据缓冲中的数据还没有都输出
            readCount=cls.outSampleCount
            writtenCount=0
            while writtenCount < readCount:
                writtenCount += cls.audioOutI2S.write(cls.wavSamplesBufMV[writtenCount:readCount])
        except (Exception) as e:
            print('caught exception {} {}'.format(type(e).__name__, e))

      

from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.http import JsonResponse
from datetime import date

from django.contrib import messages
from django.contrib.auth.models import User , auth
from .models import patient , doctor , diseaseinfo , consultation ,rating_review
from chats.models import Chat,Feedback
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables
from pathlib import Path
from django.conf import settings

# Use BASE_DIR for more reliable .env loading
env_path = os.path.join(settings.BASE_DIR, '.env')
load_dotenv(dotenv_path=env_path)



# Create your views here.


# Loading ML Model
from .ml_model import DiseasePredictor
predictor = DiseasePredictor()




def home(request):

  if request.method == 'GET':
        
      if request.user.is_authenticated:
        return render(request,'homepage/index.html')

      else :
        return render(request,'homepage/index.html')



   

       


def admin_ui(request):

    if request.method == 'GET':

      if request.user.is_authenticated:

        auser = request.user
        Feedbackobj = Feedback.objects.all()

        return render(request,'admin/admin_ui/admin_ui.html' , {"auser":auser,"Feedback":Feedbackobj})

      else :
        return redirect('home')



    if request.method == 'POST':

       return render(request,'patient/patient_ui/profile.html')





def patient_ui(request):

    if request.method == 'GET':

      if request.user.is_authenticated:

        patientusername = request.session['patientusername']
        puser = User.objects.get(username=patientusername)

        return render(request,'patient/patient_ui/profile.html' , {"puser":puser})

      else :
        return redirect('home')



    if request.method == 'POST':

       return render(request,'patient/patient_ui/profile.html')

       


def pviewprofile(request, patientusername):

    if request.method == 'GET':

          puser = User.objects.get(username=patientusername)

          return render(request,'patient/view_profile/view_profile.html', {"puser":puser})

def checkdisease(request):

  if request.method == 'GET':
    
     return render(request,'patient/checkdisease/checkdisease.html', {"list2": predictor.get_alphabetical_symptoms()})


  elif request.method == 'POST':
       
      ## access you data by playing around with the request.POST object
      
      inputno = int(request.POST["noofsym"])
      print(inputno)
      if (inputno == 0 ) :
          return JsonResponse({'predicteddisease': "none",'confidencescore': 0 })
  
      else :
        psymptoms = request.POST.getlist("symptoms[]")
        print(psymptoms)

        # Use the predictor to get results
        predicted_disease, confidencescore = predictor.predict_disease(psymptoms)
        consultdoctor = predictor.get_doctor_consultation(predicted_disease)
        
        print(f"predicted disease is : {predicted_disease}")
        print(f" confidence score of : = {confidencescore} ")
        
        confidencescore = format(confidencescore, '.0f')


        request.session['doctortype'] = consultdoctor 

        try:
            patientusername = request.session.get('patientusername')
            if patientusername:
                puser = User.objects.get(username=patientusername)
                patient = puser.patient
                diseasename = predicted_disease
                no_of_symp = inputno
                symptomsname = psymptoms
                confidence = confidencescore

                diseaseinfo_new = diseaseinfo(patient=patient,diseasename=diseasename,no_of_symp=no_of_symp,symptomsname=symptomsname,confidence=confidence,consultdoctor=consultdoctor)
                diseaseinfo_new.save()
                
                request.session['diseaseinfo_id'] = diseaseinfo_new.id
                print("disease record saved sucessfully.............................")
            else:
                print("No patientusername in session, skipping DB save.")
        except Exception as e:
            print("Failed to save disease record to database:", e)

        return JsonResponse({'predicteddisease': predicted_disease ,'confidencescore':confidencescore , "consultdoctor": consultdoctor})


   
    



   





def pconsultation_history(request):

    if request.method == 'GET':

      patientusername = request.session['patientusername']
      puser = User.objects.get(username=patientusername)
      patient_obj = puser.patient
        
      consultationnew = consultation.objects.filter(patient = patient_obj)
      
    
      return render(request,'patient/consultation_history/consultation_history.html',{"consultation":consultationnew})


def dconsultation_history(request):

    if request.method == 'GET':

      doctorusername = request.session['doctorusername']
      duser = User.objects.get(username=doctorusername)
      doctor_obj = duser.doctor
        
      consultationnew = consultation.objects.filter(doctor = doctor_obj)
      
    
      return render(request,'doctor/consultation_history/consultation_history.html',{"consultation":consultationnew})



def doctor_ui(request):

    if request.method == 'GET':

      doctorid = request.session['doctorusername']
      duser = User.objects.get(username=doctorid)

    
      return render(request,'doctor/doctor_ui/profile.html',{"duser":duser})



      


def dviewprofile(request, doctorusername):

    if request.method == 'GET':

         
         duser = User.objects.get(username=doctorusername)
         r = rating_review.objects.filter(doctor=duser.doctor)
       
         return render(request,'doctor/view_profile/view_profile.html', {"duser":duser, "rate":r} )








       
def  consult_a_doctor(request):


    if request.method == 'GET':

        
        doctortype = request.session['doctortype']
        print(doctortype)
        dobj = doctor.objects.all()
        #dobj = doctor.objects.filter(specialization=doctortype)


        return render(request,'patient/consult_a_doctor/consult_a_doctor.html',{"dobj":dobj})

   


def  make_consultation(request, doctorusername):

    if request.method == 'POST':
       

        patientusername = request.session['patientusername']
        puser = User.objects.get(username=patientusername)
        patient_obj = puser.patient
        
        
        #doctorusername = request.session['doctorusername']
        duser = User.objects.get(username=doctorusername)
        doctor_obj = duser.doctor
        request.session['doctorusername'] = doctorusername


        diseaseinfo_id = request.session['diseaseinfo_id']
        diseaseinfo_obj = diseaseinfo.objects.get(id=diseaseinfo_id)

        consultation_date = date.today()
        status = "active"
        
        consultation_new = consultation( patient=patient_obj, doctor=doctor_obj, diseaseinfo=diseaseinfo_obj, consultation_date=consultation_date,status=status)
        consultation_new.save()

        request.session['consultation_id'] = consultation_new.id

        print("consultation record is saved sucessfully.............................")

         
        return redirect('consultationview',consultation_new.id)



def  consultationview(request,consultation_id):
   
    if request.method == 'GET':

   
      request.session['consultation_id'] = consultation_id
      consultation_obj = consultation.objects.get(id=consultation_id)

      return render(request,'consultation/consultation.html', {"consultation":consultation_obj })

   #  if request.method == 'POST':
   #    return render(request,'consultation/consultation.html' )





def rate_review(request,consultation_id):
   if request.method == "POST":
         
         consultation_obj = consultation.objects.get(id=consultation_id)
         patient = consultation_obj.patient
         doctor1 = consultation_obj.doctor
         rating = request.POST.get('rating')
         review = request.POST.get('review')

         rating_obj = rating_review(patient=patient,doctor=doctor1,rating=rating,review=review)
         rating_obj.save()

         rate = int(rating_obj.rating_is)
         doctor.objects.filter(pk=doctor1).update(rating=rate)
         

         return redirect('consultationview',consultation_id)





def close_consultation(request,consultation_id):
   if request.method == "POST":
         
         consultation.objects.filter(pk=consultation_id).update(status="closed")
         
         return redirect('home')






#-----------------------------chatting system ---------------------------------------------------


def post(request):
    if request.method == "POST":
        msg = request.POST.get('msgbox', None)

        consultation_id = request.session['consultation_id'] 
        consultation_obj = consultation.objects.get(id=consultation_id)

        c = Chat(consultation_id=consultation_obj,sender=request.user, message=msg)

        #msg = c.user.username+": "+msg

        if msg != '':            
            c.save()
            print("msg saved"+ msg )
            return JsonResponse({ 'msg': msg })
    else:
        return HttpResponse('Request must be POST.')



def chat_messages(request):
   if request.method == "GET":

         consultation_id = request.session['consultation_id'] 

         c = Chat.objects.filter(consultation_id=consultation_id)
         return render(request, 'consultation/chat_body.html', {'chat': c})


#----------------------------- AI Chatbot ---------------------------------------------------

def chatbot_response(request):
    if request.method == "POST":
        user_message = request.POST.get('message')
        
        if not user_message:
            return JsonResponse({'response': "I didn't catch that. Could you please repeat?"})

        try:
            # Refresh environment variables
            from pathlib import Path
            load_dotenv(dotenv_path=Path('.') / '.env', override=True)
            
            api_key = os.getenv("GEMINI_API_KEY")
            print(f"Chatbot received message: {user_message}")
            
            if not api_key or api_key == "your_gemini_api_key_here":
                return JsonResponse({'response': "Gemini API key is missing. Please check your .env file."})

            # Initialize client with confirmed model
            client = genai.Client(api_key=api_key)
            
            # Strengthened identity in the prompt
            system_instruction = (
                "You are the PREDICO Medical Assistant. "
                "Your name is PREDICO AI. If the user asks who you are, you must clearly state: "
                "'I am your PREDICO Medical Assistant.' "
                "You are designed to help patients understand symptoms. "
                "Always provide helpful, professional health-related information."
            )
            
            # Combine role with user message
            full_prompt = f"Role: {system_instruction}\n\nUser: {user_message}"

            # Request Gemini with Safety Settings off to allow general medical advice
            # Using confirmed working model to avoid quota issues
            response = client.models.generate_content(
                model='gemini-flash-latest',
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    safety_settings=[
                        types.SafetySetting(category='HATE_SPEECH', threshold='OFF'),
                        types.SafetySetting(category='DANGEROUS_CONTENT', threshold='OFF'),
                        types.SafetySetting(category='HARASSMENT', threshold='OFF'),
                        types.SafetySetting(category='SEXUALLY_EXPLICIT', threshold='OFF'),
                    ]
                )
            )

            
            return JsonResponse({'response': response.text})

        except Exception as e:
            print("\n" + "="*50)
            print("🚀 GEMINI API ERROR DETECTED")
            print(f"Type: {type(e).__name__}")
            print(f"Message: {str(e)}")
            print("="*50 + "\n")
            
            # Final fallback 
            try:
                # Basic check for Quota
                if "429" in str(e) or "quota" in str(e).lower():
                    return JsonResponse({'response': "I'm receiving too many messages right now. Please wait a minute and try again."})
                
                client = genai.Client(api_key=api_key)
                res = client.models.generate_content(model='gemini-flash-latest', contents=user_message)
                return JsonResponse({'response': res.text})
            except:
                return JsonResponse({'response': "I'm having trouble connecting to my AI brain. Please try again in a moment."})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


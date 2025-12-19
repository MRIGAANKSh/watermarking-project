from django.shortcuts import render
from django.http import HttpResponse
from .forms import WaterMarkForm
from .water import watermarkImage

# Main page
def index(request):
    if request.method == 'POST':
        form = WaterMarkForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()

            # Use the correct form field names
            cover_file = request.FILES.get('coverImg')
            watermark_file = request.FILES.get('watermarkImg')

            if cover_file and watermark_file:
                # Call watermark function with uploaded files
                watermarkImage(cover_file, watermark_file)
            else:
                return HttpResponse("Error: Both images must be uploaded.")

            return render(request, 'index.html', {
                'form': form,
                "success": True,
                "processed": True,
                "embed": True,
                "recovered": True
            })
    else:
        form = WaterMarkForm()

    return render(request, 'index.html', {
        'form': form,
        "success": False,
        "processed": False,
        "embed": False,
        "recovered": False
    })

# Success page
def success(request):
    return HttpResponse("Successfully uploaded")

# Optional views if you want separate actions
def process(request):
    form = WaterMarkForm()
    return render(request, 'index.html', {'form': form, "success": True, "processed": True, "embed": False, "recovered": False})

def embed(request):
    form = WaterMarkForm()
    return render(request, 'index.html', {'form': form, "success": True, "processed": True, "embed": True, "recovered": False})

def recover(request):
    form = WaterMarkForm()
    return render(request, 'index.html', {'form': form, "success": True, "processed": True, "embed": True, "recovered": True})
